import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

RUNNER = Path(__file__).resolve().parents[1] / 'scripts/heavy_fixture.py'


class FixtureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        # Test namespace is separate from the real lease.
        self.env = dict(os.environ, WORKFLOW_FIXTURE_TEST_ROOT=str(self.root))

    def cli(self, *args, **kw):
        return subprocess.run([sys.executable, RUNNER, *args], env=self.env,
                              capture_output=True, text=True, timeout=10, **kw)

    def start_fixture(self):
        child = 'import os,time; os.setsid(); time.sleep(60)'
        code = ('import subprocess,sys,time; from pathlib import Path; '
                f'p=subprocess.Popen([sys.executable,"-c",{child!r}]); '
                f'Path({str(self.root / "pid")!r}).write_text(str(p.pid)); time.sleep(60)')
        p = subprocess.Popen([sys.executable, RUNNER, 'run', '--owner', 'developer:test', '--',
                              sys.executable, '-c', code], env=self.env, stdout=subprocess.DEVNULL)
        self.addCleanup(self.cli, 'reset')
        self.addCleanup(p.wait, 8)
        self.addCleanup(lambda: p.poll() is None and p.terminate())
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline and not (self.root / 'pid').exists():
            time.sleep(.025)
        self.assertTrue((self.root / 'pid').exists())
        return p, int((self.root / 'pid').read_text())

    def test_contention_and_interrupt(self):
        p, child = self.start_fixture()
        retry = self.cli('run', '--owner', 'reviewer:test', '--', '/bin/false')
        self.assertEqual(retry.returncode, 75, retry.stderr)
        self.assertEqual(json.loads(retry.stdout)['reason'], 'fixture_busy')
        self.assertEqual(self.cli('reset').returncode, 75)
        p.terminate()
        p.wait(8)
        self.assertFalse(Path(f'/proc/{child}').exists())
        self.assertEqual(self.cli('run', '--owner', 'reviewer:test', '--', '/bin/true').returncode, 0)

    def test_reset_after_supervisor_kill(self):
        p, child = self.start_fixture()
        p.kill()
        p.wait(4)
        self.assertEqual(json.loads(self.cli('status').stdout)['state'], 'stale')
        self.assertEqual(self.cli('run', '--owner', 'reviewer:test', '--', '/bin/true').returncode, 75)
        self.assertEqual(self.cli('reset').returncode, 0)
        self.assertEqual(json.loads(self.cli('status').stdout)['state'], 'free')
        if Path(f'/proc/{child}/stat').exists():
            self.assertEqual(Path(f'/proc/{child}/stat').read_text().rsplit(')', 1)[1].split()[0], 'Z')

    def test_failed_command_cleans_and_propagates_exit(self):
        self.assertEqual(self.cli('run', '--owner', 'developer:test', '--', '/bin/sh', '-c', 'exit 9').returncode, 9)
        self.assertEqual(json.loads(self.cli('status').stdout)['state'], 'free')
