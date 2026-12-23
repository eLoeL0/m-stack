"""Tests for claude/hooks/typecheck-turns.{py,sh}. No real type-check runs.

Run: /usr/bin/python3 <this file>
"""

import json
import os
import shutil
import signal
import subprocess
import tempfile
import time
import unittest

HOOKS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "claude", "hooks"
)
SH = os.path.realpath(os.path.join(HOOKS, "typecheck-turns.sh"))
PY = os.path.realpath(os.path.join(HOOKS, "typecheck-turns.py"))
NOTICE = "waits its turn"
NO_LOCK = "without the lock"

# Logs its start and end, then does what the FAKE_* env vars say.
FAKE = """#!/bin/bash
now() { /usr/bin/perl -MTime::HiRes=time -e 'printf "%.3f", time'; }
echo "start $(now) $(basename "$0") $*" >> "$FAKE_LOG"
if [ -n "$FAKE_CAT" ]; then cat; fi
sleep "${FAKE_SLEEP:-0}"
echo "end $(now)" >> "$FAKE_LOG"
exit "${FAKE_EXIT:-0}"
"""


class ShellCases:
    shell = ""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        self.log = os.path.join(self.dir, "log")
        self.lock = os.path.join(self.dir, "agent-typecheck.lock")
        bin_dir = os.path.join(self.dir, "bin")
        os.mkdir(bin_dir)
        for name in ("pnpm", "npx", "npm", "node", "tsc"):
            path = os.path.join(bin_dir, name)
            with open(path, "w") as f:
                f.write(FAKE)
            os.chmod(path, 0o755)
        self.env = {
            "PATH": bin_dir + ":/usr/bin:/bin",
            "FAKE_LOG": self.log,
            "TYPECHECK_TURNS_DIR": self.dir,
            "TYPECHECK_TURNS_LIMIT": "10",
        }

    def start(self, command, **env):
        args = [self.shell, "-f"] if self.shell.endswith("zsh") else [self.shell]
        return subprocess.Popen(
            args + ["-c", f". {SH}\n{command}"],
            env={**self.env, **env}, start_new_session=True, text=True,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )

    def run_sh(self, command, **env):
        proc = self.start(command, **env)
        out, err = proc.communicate(timeout=15)
        return proc.returncode, out, err

    def log_lines(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return f.read().splitlines()

    def wait_for_starts(self, count):
        deadline = time.time() + 5
        while sum(l.startswith("start") for l in self.log_lines()) < count:
            self.assertLess(time.time(), deadline, "the fake program did not start")
            time.sleep(0.02)

    def hold_lock(self, seconds="30"):
        holder = subprocess.Popen(
            ["/usr/bin/lockf", "-k", "-s", self.lock, "/bin/sh", "-c",
             f"echo held; exec sleep {seconds}"],
            stdout=subprocess.PIPE, start_new_session=True,
        )
        self.addCleanup(self.stop, holder)
        holder.stdout.readline()
        return holder

    def stop(self, proc):
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGKILL)
        proc.wait()
        proc.stdout.close()

    def push_pid(self, name, pid):
        os.mkdir(os.path.join(self.dir, name))
        with open(os.path.join(self.dir, name, "pid"), "w") as f:
            f.write(str(pid))

    def test_two_checks_do_not_overlap(self):
        first = self.start("pnpm typecheck", FAKE_SLEEP="1")
        self.wait_for_starts(1)
        second = self.start("npx tsc --noEmit", FAKE_SLEEP="0.2")
        _, err1 = first.communicate(timeout=15)
        _, err2 = second.communicate(timeout=15)
        self.assertEqual([l.split()[0] for l in self.log_lines()],
                         ["start", "end", "start", "end"])
        times = [float(l.split()[1]) for l in self.log_lines()]
        self.assertGreaterEqual(times[2], times[1])
        self.assertEqual(err1, "")
        self.assertEqual(err2.count("\n"), 1)
        self.assertIn(NOTICE, err2)

    def test_exit_code_passes_through(self):
        for command in ("pnpm typecheck", "tsc", "(tsc)", "set -e; tsc; exit 9"):
            with self.subTest(command):
                self.assertEqual(self.run_sh(command, FAKE_EXIT="2"), (2, "", ""))

    def test_stdin_and_stdout_pass_through(self):
        command = "echo hello | pnpm typecheck | tr a-z A-Z"
        self.assertEqual(self.run_sh(command, FAKE_CAT="1"), (0, "HELLO\n", ""))
        out_file = os.path.join(self.dir, "out")
        self.run_sh(f"echo hello | FAKE_CAT=1 tsc > {out_file} 2>&1")
        with open(out_file) as f:
            self.assertEqual(f.read(), "hello\n")

    def test_var_prefix_and_time(self):
        self.assertEqual(self.run_sh("FAKE_EXIT=3 pnpm typecheck")[0], 3)
        self.assertEqual(self.run_sh("time pnpm typecheck", FAKE_EXIT="4")[0], 4)

    def test_checks_take_the_lock(self):
        self.hold_lock()
        for command in (
            "tsc", "pnpm -w typecheck", "pnpm run typecheck:gate", "npm run typecheck",
            "node node_modules/@typescript/native/bin/tsc --noEmit",
        ):
            with self.subTest(command):
                _, _, err = self.run_sh(command, TYPECHECK_TURNS_LIMIT="0")
                self.assertIn(NO_LOCK, err)

    def test_other_commands_do_not_take_the_lock(self):
        self.hold_lock()
        for command in (
            "pnpm install", "tsc --watch", "tsc -w", "pnpm exec tsc -w",
            "npx tsc --version", "pnpm -v",
        ):
            with self.subTest(command):
                self.assertEqual(self.run_sh(command), (0, "", ""))
                program, args = command.split(" ", 1)
                self.assertTrue(self.log_lines()[-2].endswith(f" {program} {args}"))

    def test_time_out_runs_the_command_anyway(self):
        self.hold_lock()
        began = time.time()
        code, _, err = self.run_sh("tsc", TYPECHECK_TURNS_LIMIT="1", FAKE_EXIT="2")
        self.assertEqual(code, 2)
        self.assertLess(time.time() - began, 4)
        self.assertIn(NOTICE, err)
        self.assertIn(NO_LOCK, err)
        self.assertEqual(len(self.log_lines()), 2)

    def test_lock_file_that_cannot_open_runs_the_command(self):
        code, _, err = self.run_sh("tsc", TYPECHECK_TURNS_DIR="/nonexistent", FAKE_EXIT="2")
        self.assertEqual(code, 2)
        self.assertIn(NO_LOCK, err)

    def test_live_push_check_goes_first(self):
        self.push_pid("ares-wf-bg-typecheck.lock", os.getpid())
        proc = self.start("pnpm typecheck")
        time.sleep(0.7)
        self.assertEqual(self.log_lines(), [])
        shutil.rmtree(os.path.join(self.dir, "ares-wf-bg-typecheck.lock"))
        _, err = proc.communicate(timeout=15)
        self.assertEqual(len(self.log_lines()), 2)
        self.assertIn(NOTICE, err)

    # A push to production holds this lock for its whole run, tests included.
    def test_long_push_lock_does_not_wait(self):
        self.push_pid("ares-wf-gate.lock", os.getpid())
        self.assertEqual(self.run_sh("tsc"), (0, "", ""))

    def test_dead_or_empty_push_pid_does_not_wait(self):
        dead = subprocess.Popen(["/usr/bin/true"])
        dead.wait()
        for pid in (dead.pid, ""):
            self.push_pid("ares-wf-bg-typecheck.lock", pid)
            self.assertEqual(self.run_sh("tsc"), (0, "", ""))
            shutil.rmtree(os.path.join(self.dir, "ares-wf-bg-typecheck.lock"))

    def test_killed_holder_frees_the_lock(self):
        holder = self.start("tsc", FAKE_SLEEP="30")
        self.wait_for_starts(1)
        os.killpg(holder.pid, signal.SIGKILL)
        holder.communicate()
        self.assertEqual(self.run_sh("tsc"), (0, "", ""))


class ZshTest(ShellCases, unittest.TestCase):
    shell = "/bin/zsh"

    # Only here, because it takes 7 s and the logic is the same in bash.
    def test_push_that_starts_during_the_wait_goes_first(self):
        holder = self.hold_lock()
        proc = self.start("tsc", TYPECHECK_TURNS_LIMIT="7")
        time.sleep(0.5)
        self.push_pid("ares-wf-bg-typecheck.lock", os.getpid())
        time.sleep(5)  # The first slice of the wait ends.
        self.stop(holder)
        time.sleep(0.5)
        self.assertEqual(self.log_lines(), [])
        shutil.rmtree(os.path.join(self.dir, "ares-wf-bg-typecheck.lock"))
        self.assertNotIn(NO_LOCK, proc.communicate(timeout=15)[1])


class BashTest(ShellCases, unittest.TestCase):
    shell = "/bin/bash"


class HookTest(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.home)
        self.turns = os.path.join(self.home, ".claude", "hooks", "typecheck-turns.sh")
        os.makedirs(os.path.dirname(self.turns))
        os.symlink(SH, self.turns)

    def hook_raw(self, text):
        proc = subprocess.run(
            ["/usr/bin/python3", PY], input=text, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env={"HOME": self.home, "PATH": "/usr/bin:/bin"},
        )
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        return proc.stdout

    def hook(self, **tool_input):
        return self.hook_raw(json.dumps({"tool_name": "Bash", "tool_input": tool_input}))

    def updated(self, **tool_input):
        output = json.loads(self.hook(**tool_input))["hookSpecificOutput"]
        self.assertEqual(set(output), {"hookEventName", "updatedInput"})
        return output["updatedInput"]

    def test_fields_are_kept(self):
        self.assertEqual(
            self.updated(command="pnpm typecheck | tail", description="Check types", timeout=1000),
            {"command": f". {self.turns}\npnpm typecheck | tail",
             "description": "Check types", "timeout": 301000},
        )

    def test_timeout_rules(self):
        self.assertEqual(self.updated(command="tsc")["timeout"], 420000)
        self.assertEqual(self.updated(command="tsc", timeout=600000)["timeout"], 600000)

    def test_background_keeps_its_timeout(self):
        self.assertNotIn("timeout", self.updated(command="tsc", run_in_background=True))
        kept = self.updated(command="tsc", run_in_background=True, timeout=5000)
        self.assertEqual(kept["timeout"], 5000)

    def test_workspace_root_flag_is_not_a_watch(self):
        self.updated(command="pnpm -w typecheck")
        self.updated(command="npx tsc --noEmit | wc -w")

    def test_no_output(self):
        for command in ("git status", "tsc --watch", "pnpm exec tsc -w",
                        f". {self.turns}\ntsc"):
            with self.subTest(command):
                self.assertEqual(self.hook(command=command), "")
        self.assertEqual(self.hook_raw("not json"), "")

    def test_missing_sh_file_gives_no_output(self):
        os.remove(self.turns)
        self.assertEqual(self.hook(command="tsc"), "")


if __name__ == "__main__":
    unittest.main()
