"""Owned subprocess lifecycle shared by CLI usage collectors."""
import json
import os
import signal
import subprocess
import tempfile

CALL_TIMEOUT_S = 120  # agy's native /usage report can take 90 seconds on a cold start
MAX_OUTPUT = 8 * 1024 * 1024


def run_cli(cmd, *, timeout=CALL_TIMEOUT_S, **kwargs):
    """Own only this probe's process group. Give CodexBar time to cancel its native children first."""
    with tempfile.TemporaryFile() as output:
        with subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.DEVNULL,
                              start_new_session=True) as proc:
            try:
                proc.wait(timeout=timeout)
            finally:
                if proc.poll() is None:
                    try:
                        proc.terminate()
                        proc.wait(timeout=5)
                    except (ProcessLookupError, subprocess.TimeoutExpired):
                        pass
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
            output.seek(0)
            return subprocess.CompletedProcess(cmd, proc.returncode, output.read(MAX_OUTPUT + 1).decode("utf-8", "replace"))


def cli_json(cmd, runner=None):
    """One usage CLI call -> (returncode, parsed JSON); (None, None) when it could not run, printed more than
    MAX_OUTPUT or printed no JSON. A nonzero returncode can still carry usable JSON."""
    try:
        proc = (runner or run_cli)(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                   timeout=CALL_TIMEOUT_S, shell=False)
        if len(proc.stdout.encode("utf-8")) > MAX_OUTPUT:
            return None, None
        return proc.returncode, json.loads(proc.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None, None
