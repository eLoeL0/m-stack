#!/bin/bash
# Model · effort · RAM · swap. Xirp's wrapper still runs (it relays context size to Xirp); its cost text is dropped.
input=$(cat)

[ -x /Users/martinhatlas/.claude/xirp-statusline-wrapper.sh ] && printf '%s' "$input" | /Users/martinhatlas/.claude/xirp-statusline-wrapper.sh >/dev/null

IFS=$'\t' read -r model effort < <(jq -r --slurpfile s /Users/martinhatlas/.claude/settings.json '
  (.model.id // "" | sub("\\[.*\\]$"; "")) as $id
  | [ (.model.display_name // .model.id // "?"),
      (.effort.level // $s[0].modelSettings[$id].effortLevel // $s[0].effortLevel // "default") ]
  | @tsv' <<<"$input" 2>/dev/null)

ram=$(vm_stat | awk -v total="$(sysctl -n hw.memsize)" '
  /page size of/                 { ps = $8 }
  /^Anonymous pages/             { anon = $3 }
  /^Pages purgeable/             { purg = $3 }
  /^Pages wired down/            { wired = $4 }
  /^Pages occupied by compressor/{ comp = $5 }
  END { printf "%.1f/%.0f GB", (anon - purg + wired + comp) * ps / 1073741824, total / 1073741824 }')

# macOS adds/removes 1 GB swap files on demand (max 100), so the real ceiling is files so far + free disk on the swap volume.
swapfile_prefix=$(sysctl -n vm.swapfileprefix)
swap=$({ sysctl -n vm.swapusage; df -P -k "${swapfile_prefix%/*}"; } | awk '
  NR == 1 { gsub(/M/, ""); used = $6; allocated = $3 }
  NR == 3 { disk_free = $4 / 1024 }
  END { max = allocated + disk_free; if (max > 102400) max = 102400
        printf "%.1f/%.1f GB", used / 1024, max / 1024 }')

printf '%s · %s · RAM %s · Swap %s\n' "${model:-?}" "${effort:-default}" "$ram" "$swap"
