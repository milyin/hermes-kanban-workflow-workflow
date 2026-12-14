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
DETACHED = """
import os
from pathlib import Path
import signal
import sys
import time

signal.signal(signal.SIGTERM, signal.SIG_IGN)
Path(sys.argv[1]).write_text(os.readlink('/proc/self'))
time.sleep(8)
"""


class FixtureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        # Test namespace is separate from the real lease.
        self.env = dict(os.environ, WORKFLOW_FIXTURE_TEST_ROOT=str(self.root))

    def cli(self, *args, runner=(RUNNER,), **kw):
        return subprocess.run([sys.executable, *runner, *args], env=self.env,
                              capture_output=True, text=True, timeout=10, **kw)

    def with_fault(self, code):
        wrapper = ('import sys, time; from pathlib import Path; '
                   f'sys.path.insert(0, {str(RUNNER.parent)!r})\n'
                   'import heavy_fixture as fixture\n'
                   f'{code}\n'
                   'sys.exit(fixture.cli())\n')
        return '-B', '-c', wrapper

    def wait_for(self, name):
        path = self.root / name
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline:
            if path.exists() and path.read_text():
                return path.read_text()
            time.sleep(.025)
        self.fail(f'missing fixture marker {name}')

    def start_fixture(self):
        child = "import os,time; from pathlib import Path; Path('pid').write_text(os.readlink('/proc/self')); time.sleep(8)"
        code = ('import subprocess,sys,time; '
                f'subprocess.Popen([sys.executable,"-c",{child!r}],start_new_session=True); time.sleep(8)')
        p = subprocess.Popen([sys.executable, RUNNER, 'run', '--owner', 'developer:test', '--',
                              sys.executable, '-c', code], env=self.env, cwd=self.root, stdout=subprocess.DEVNULL)
        self.addCleanup(p.wait, 8)
        self.addCleanup(lambda: p.poll() is None and p.terminate())
        return p, self.wait_for('pid')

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

    def test_supervisor_dies_after_command_exit(self):
        # With visible procfs and the command already exited, supervisor death
        # still leaves the lease unverified.
        runner = self.with_fault("""
def stop_in_cleanup(index):
    Path('teardown').write_text(fixture.CHILDREN.read_text().strip() or 'empty')
    time.sleep(8)
fixture.clean = stop_in_cleanup
""")
        with subprocess.Popen([sys.executable, *runner, 'run', '--owner', 'reviewer:test', '--', '/bin/true'],
                              env=self.env, cwd=self.root) as p:
            try:
                self.assertEqual(self.wait_for('teardown'), 'empty')
                self.assertEqual(json.loads(self.cli('status').stdout)['state'], 'busy')
            finally:
                p.kill()
        self.assertEqual(p.returncode, -signal.SIGKILL)
        self.assertEqual(json.loads(self.cli('status').stdout)['state'], 'stale')
        self.assertEqual(self.cli('run', '--owner', 'reviewer:test', '--', '/bin/true').returncode, 75)
        reset = self.cli('reset')
        self.assertEqual(reset.returncode, 74)
        self.assertEqual(json.loads(reset.stdout)['reason'], 'fixture_cleanup_unverified')
        self.assertTrue((self.root / 'owner.json').exists())

    def test_procfs_missing_before_launch(self):
        runner = self.with_fault("fixture.CHILDREN = Path('missing-children')")
        result = self.cli('run', '--owner', 'reviewer:test', '--', '/usr/bin/touch', 'started',
                          runner=runner, cwd=self.root)
        self.assertEqual(result.returncode, 74, result)
        self.assertIn('missing-children', json.loads(result.stdout)['detail'])
        self.assertFalse((self.root / 'started').exists())
        self.assertEqual(json.loads(self.cli('status').stdout)['state'], 'free')

    def test_procfs_uses_ancestor_pid_numbers(self):
        runner = self.with_fault("""
read_text = Path.read_text
offset = 10_000_000
def prefix_pids(status):
    pids = next(line.split()[1:] for line in status.splitlines() if line.startswith('NSpid:'))
    return 'NSpid: ' + ' '.join([str(int(pids[0]) + offset), *pids])
def ancestor_view(path):
    if path == fixture.CHILDREN:
        return ' '.join(str(int(pid) + offset) for pid in read_text(path).split())
    if path == fixture.PROC / 'self/status':
        return prefix_pids(read_text(path))
    if path.parent.parent == fixture.PROC and path.name == 'status':
        pid = int(path.parent.name) - offset
        return prefix_pids(read_text(fixture.PROC / str(pid) / 'status'))
    return read_text(path)
Path.read_text = ancestor_view
""")
        # With the direct command still alive at timeout, teardown must
        # translate the procfs PID before opening and signaling its pidfd.
        result = self.cli('run', '--owner', 'reviewer:test', '--timeout', '1', '--',
                          '/bin/sleep', '8', runner=runner, cwd=self.root)
        self.assertEqual(result.returncode, 124, result)
        self.assertEqual(json.loads(self.cli('status').stdout)['state'], 'free')

    def test_procfs_missing_after_launch(self):
        runner = self.with_fault("""
verify = fixture.verify_procfs
def lose_visibility_after_preflight():
    index = verify()
    fixture.CHILDREN = Path('missing-children')
    return index
fixture.verify_procfs = lose_visibility_after_preflight
""")
        result = self.cli('run', '--owner', 'reviewer:test', '--', '/usr/bin/touch', 'started',
                          runner=runner, cwd=self.root)
        self.assertEqual(result.returncode, 74, result)
        self.assertIn('missing-children', json.loads(result.stdout)['detail'])
        self.assertTrue((self.root / 'started').exists())
        self.assertEqual(json.loads(self.cli('status').stdout)['state'], 'stale')
        self.assertEqual(self.cli('reset').returncode, 74)

    def test_procfs_race_during_detached_child_cleanup(self):
        runner = self.with_fault("""
read_children = fixture.proc_children
def flaky_children():
    if Path('owner.json').exists():
        if not Path('missing-sample').exists():
            Path('missing-sample').touch()
            raise FileNotFoundError('injected missing children file')
        if not Path('empty-sample').exists():
            Path('empty-sample').touch()
            return []
    return read_children()
fixture.proc_children = flaky_children
""")
        # The detached process replaces its environment before the command
        # exits, so only subreaper adoption can establish ownership.
        code = f"""
import subprocess, sys, time
from pathlib import Path
subprocess.Popen([sys.executable, '-c', {DETACHED!r}, 'pid'], env={{}}, start_new_session=True)
deadline = time.monotonic() + 3
while time.monotonic() < deadline:
    if Path('pid').exists() and Path('pid').read_text():
        sys.exit(0)
    time.sleep(.02)
sys.exit(1)
"""
        result = self.cli('run', '--owner', 'reviewer:test', '--timeout', '4', '--',
                          sys.executable, '-c', code, runner=runner, cwd=self.root)
        self.assertEqual(result.returncode, 0, result)
        self.assertTrue((self.root / 'missing-sample').exists())
        self.assertTrue((self.root / 'empty-sample').exists())
        self.assertFalse(Path('/proc', self.wait_for('pid')).exists())
        self.assertEqual(json.loads(self.cli('status').stdout)['state'], 'free')
        self.assertEqual(self.cli('run', '--owner', 'reviewer:test', '--', '/bin/true').returncode, 0)

    def test_failed_command_cleans_and_propagates_exit(self):
        self.assertEqual(self.cli('run', '--owner', 'developer:test', '--', '/bin/sh', '-c', 'exit 9').returncode, 9)
        self.assertEqual(json.loads(self.cli('status').stdout)['state'], 'free')
