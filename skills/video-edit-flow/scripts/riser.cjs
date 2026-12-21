#!/usr/bin/env node
'use strict';
// SH2 from the eFirma sound maker with the additional mix envelope used in V7.1.
// Takes one complete interval from first input through the gap before the downbeat.
const { writeFileSync } = require('node:fs');
const rate = 48000;
const original = 'SH2-35.36.30.0.62.100.57.125.120.71';
const ranges = [[20,200],[-24,36],[0,100],[0,100],[0,100],[0,100],[-61,6],[0,410],[20,120],[0,100]];

function parse(code) {
  if (!/^SH2-\d{1,3}\.-?\d{1,3}(\.\d{1,3}){8}$/.test(code)) throw new Error('Expected a ten-field SH2 preset');
  const values = code.slice(4).split('.').map(Number);
  values[6] -= 61;
  for (const [i, [lo, hi]] of ranges.entries()) {
    if (values[i] < lo || values[i] > hi) throw new RangeError('SH2 field ' + (i + 1) + ' is out of range');
  }
  return values;
}

function noise(seed){
  let s=seed|0;
  return ()=>{s^=s<<13;s^=s>>>17;s^=s<<5;return s/2147483648};
}
// Constant-energy band-pass, with a moving centre and no coefficient discontinuities.
function band(q){
  let m=0,l=0;
  const k=1/q;
  return (v,hz)=>{
    const g=Math.tan(Math.PI*hz/rate), f=(m+g*(v-l))/(1+g*(g+k));
    l+=2*g*f; m=2*f-m;
    return f*Math.sqrt(k/g);
  };
}

// Two-pole Butterworth filter. The bass has its own signal path under the moving breath.
function lowpass(hz){
  const g=Math.tan(Math.PI*hz/rate), k=Math.SQRT2;
  const norm=1/(1+g*(g+k));
  let m=0,l=0;
  return v=>{
    const mid=(m+g*(v-l))*norm, low=l+g*mid;
    m=2*mid-m;l=2*low-l;
    return low;
  };
}
function synth(values,frames){
  const [base,lift,sh,rough,bright,bend,trim,gap,bassHz,bassLevel]=values;
  const len=frames-48*gap;
  const stereo=[new Float32Array(frames),new Float32Array(frames)];
  if(trim===-61)return stereo;
  const wind=noise(37281),side=noise(67231),dust=noise(143365),floor=noise(11857);
  const drive=10**(trim/20), shape=.48+2*bend/100, air=sh/100, grit=rough/100;
  const bass=band(2.7), warmth=band(1.54), subcut=lowpass(1.48*bassHz);
  const colour=Math.round(100*160**(bright/100)), filter=[lowpass(colour),lowpass(colour)];
  const breath=[0,1].map(()=>[band(.94),band(1.56),band(1.24),band(.78)]);
  const depth=band(1.38), body=band(.86), cloud=band(.73), grain=band(.79);
  for(let i=0;i<len;i++){
    const u=i/(len-1),curve=u**shape,progress=.44*u+.56*curve;
    const hz=Math.max(20,base*2**(lift*progress/12));
    const attack=Math.min(1,i/3600),release=Math.min(1,(len-1-i)/1750);
    const env=drive*(.095+.905*curve)*(.5-.5*Math.cos(Math.PI*attack))*(.5-.5*Math.cos(Math.PI*release));
    const a=wind(),b=side(),d=dust(),s=floor();
    // Independent, stationary low band. No engine harmonics or pitch-locked flutter.
    const sub=subcut(.95*bass(s,bassHz)+.32*warmth(s,bassHz*1.14));
    const low=.166*(bassLevel/100)*Math.tanh(sub*1.33);
    const gust=cloud(d,7.2),speckle=grain(a,109);
    const texture=1+grit*(.33*Math.tanh(gust*1.5)+.46*Math.tanh(speckle*1.8));
    const billow=.47*depth(d,hz)+.36*body(a,hz*2.9);
    const sweep=(hz/64)**.69;
    const h1=Math.min(1750,370*sweep),h2=Math.min(3870,930*sweep);
    const h3=Math.min(6900,1790*sweep),h4=Math.min(9100,3380*sweep);
    for(let j=0;j<2;j++){
      const [chest,mid,high,edge]=breath[j];
      const src=.83*a+(j===0?1:-1)*.52*b+.24*d;
      const breathWave=.62*chest(src,h1)+.71*mid(src,h2)+.53*high(src,h3)+.19*edge(src,h4);
      const windMix=(1-.65*air)*billow+air*(.64+.18*progress)*breathWave;
      const noiseLayer=filter[j](.265*Math.tanh(1.23*texture*windMix));
      const sum=low+noiseLayer;
      // A soft ceiling keeps the maximum boost safe without squeezing quieter settings.
      const limited=Math.abs(sum)<=.26?sum:Math.sign(sum)*(.26+.061*Math.tanh((Math.abs(sum)-.26)/.061));
      stereo[j][i]=limited*env;
    }
  }
  return stereo;
}

// Stereo 32-bit IEEE float WAV. Leave the final gap exactly zero on both channels.
function render(values, frames) {
  const count = frames - 48 * values[7];
  if (!Number.isSafeInteger(frames) || count <= 1751 || frames > 60 * rate) {
    throw new RangeError('Use at most 60 seconds and leave over 1751 samples before the gap for the release');
  }
  const [left, right] = synth(values, frames);
  const bytes = 8 * frames;
  const wav = Buffer.alloc(44 + bytes);
  wav.write('RIFF', 0);
  wav.writeUInt32LE(36 + bytes, 4);
  wav.write('WAVEfmt ', 8);
  wav.writeUInt32LE(16, 16);
  wav.writeUInt16LE(3, 20);
  wav.writeUInt16LE(2, 22);
  wav.writeUInt32LE(rate, 24);
  wav.writeUInt32LE(rate * 8, 28);
  wav.writeUInt16LE(8, 32);
  wav.writeUInt16LE(32, 34);
  wav.write('data', 36);
  wav.writeUInt32LE(bytes, 40);
  for (let i = 0; i < count; i++) {
    const u = Math.min(1, i / (count - 1 - 1750));
    const open = Math.min(1, i / (rate * .47));
    const gain = (.42 + .58 * Math.expm1(1.85 * u) / Math.expm1(1.85)) * (.5 - .5 * Math.cos(Math.PI * open));
    wav.writeFloatLE(left[i] * gain, 44 + 8 * i);
    wav.writeFloatLE(right[i] * gain, 48 + 8 * i);
  }
  return wav;
}

try {
  const [file, code = original, interval = '107200'] = process.argv.slice(2);
  if (!file || process.argv.length > 5 || !/^\d+$/.test(interval)) {
    throw new Error('Usage: node riser.cjs NEW.wav [SH2-preset [stereo-sample-frames]]');
  }
  writeFileSync(file, render(parse(code), Number(interval)), { flag: 'wx' });
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
