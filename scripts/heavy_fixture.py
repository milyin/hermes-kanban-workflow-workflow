#!/usr/bin/env python3
"""Serialize managed Linux test fixtures for this deployment and Unix user."""
import argparse
import ctypes
import fcntl
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time
import uuid

TAG = 'HERMES_PROJECT_HEAVY_FIXTURE_ID'
LIVE_ROOT = Path(f'/tmp/hermes-kanban-workflow-dev-heavy-fixture-{os.getuid()}')
BUSY = 75
PROC = Path('/proc')
CHILDREN = PROC / 'thread-self/children'
# Linux __WALL includes children that do not use SIGCHLD as their exit signal.
WAIT_ALL = 0x40000000
CHECK_CHILD = WAIT_ALL | os.WEXITED | os.WNOHANG | os.WNOWAIT


def emit(**fields):
    print(json.dumps(fields), flush=True)


def namespace_pids(status):
    for line in status.read_text().splitlines():
        if line.startswith('NSpid:'):
            return list(map(int, line.split()[1:]))
    raise ValueError(f'procfs PID identity unavailable in {status}')


def proc_children():
    return list(map(int, CHILDREN.read_text().split()))


def local_pid(pid, namespace_index):
    if namespace_index == 0:
        return pid
    # procfs may number processes in an ancestor namespace.
    pids = namespace_pids(PROC / str(pid) / 'status')
    return pids[namespace_index] if namespace_index < len(pids) else None


def signal_child(pid, namespace_index, sig):
    try:
        pid = local_pid(pid, namespace_index)
        if pid is None:
            return False
        fd = os.pidfd_open(pid)
        try:
            # Check ownership of the exact process the pidfd refers to.
            os.waitid(os.P_PIDFD, fd, CHECK_CHILD)
            signal.pidfd_send_signal(fd, sig)
            return True
        finally:
            os.close(fd)
    except (FileNotFoundError, ProcessLookupError, ChildProcessError):
        return False


def verify_procfs():
    pids = namespace_pids(PROC / 'self/status')
    if not pids or pids[-1] != os.getpid():
        raise ValueError('procfs PID identity does not match the supervisor')
    namespace_index = len(pids) - 1
    # A stable direct child verifies enumeration, PID translation and pidfd
    # ownership before an arbitrary fixture command can start.
    with subprocess.Popen(['/bin/cat'], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL) as probe:
        for pid in proc_children():
            if local_pid(pid, namespace_index) == probe.pid and signal_child(pid, namespace_index, 0):
                return namespace_index
    raise ValueError("procfs cannot enumerate the supervisor's child")


def reap():
    while True:
        try:
            if os.waitpid(-1, os.WNOHANG | WAIT_ALL)[0] == 0:
                return False
        except ChildProcessError:
            return True


def clean(namespace_index):
    error = None
    for sig, duration in ((signal.SIGTERM, 1), (signal.SIGKILL, 3)):
        deadline = time.monotonic() + duration
        while time.monotonic() < deadline:
            reaped_all = reap()
            try:
                pids = proc_children()
                # The children file can omit live children during concurrent exit.
                if reaped_all and not pids:
                    return True
                for pid in pids:
                    signal_child(pid, namespace_index, sig)
            except OSError as exc:
                error = exc
            else:
                error = None
            time.sleep(.04)
    reaped_all = reap()
    if reaped_all and not proc_children():
        return True
    if error is not None:
        raise error
    return False


def record(path, owner):
    temp = path.with_suffix('.new')
    with temp.open('w') as stream:
        json.dump(owner, stream)
        stream.flush()
        os.fsync(stream.fileno())
    temp.replace(path)


def run(args, state):
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command or args.timeout <= 0:
        raise ValueError('run requires a command after -- and a positive timeout')
    if ctypes.CDLL(None, use_errno=True).prctl(36, 1, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), 'cannot supervise fixture descendants')
    namespace_index = verify_procfs()
    token = uuid.uuid4().hex
    child = None
    interrupted = 0
    cleaned = False

    def stop(signum, _frame):
        nonlocal interrupted
        interrupted = signum

    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, stop)
    record(state, {'owner': args.owner, 'token': token, 'pid': os.getpid()})
    try:
        child = subprocess.Popen(command, env={**os.environ, TAG: token}, start_new_session=True)
        deadline = time.monotonic() + args.timeout
        while child.poll() is None and not interrupted and time.monotonic() < deadline:
            time.sleep(.05)
        code = 128 + interrupted if interrupted else (124 if child.returncode is None else child.returncode)
    finally:
        cleaned = clean(namespace_index)
        if cleaned:
            state.unlink()
    if not cleaned:
        emit(state='stale', reason='fixture_cleanup_failed')
        return 74
    # 75 is reserved for admission, not for the fixture command.
    return (1 if code == BUSY else code) if code >= 0 else 128 - code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    sub.add_parser('status')
    sub.add_parser('reset')
    launch = sub.add_parser('run')
    launch.add_argument('--owner', required=True)
    launch.add_argument('--timeout', type=int, default=600)
    launch.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    root = Path(os.environ.get('WORKFLOW_FIXTURE_TEST_ROOT', LIVE_ROOT))
    root.mkdir(mode=0o700, exist_ok=True)
    mode = root.lstat()
    if mode.st_uid != os.getuid() or not stat.S_ISDIR(mode.st_mode) or mode.st_mode & 0o077:
        raise ValueError('unsafe fixture state directory')
    if TAG in os.environ:
        raise ValueError('nested fixture admission is not supported')
    state = root / 'owner.json'
    fd = os.open(root / 'lease.lock', os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'r+'):
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            try:
                active = json.loads(state.read_text())['owner']
            except (FileNotFoundError, ValueError, KeyError):
                active = None
            emit(state='busy', reason='fixture_busy', owner=active)
            return 0 if args.action == 'status' else BUSY
        owner = json.loads(state.read_text()) if state.exists() else None
        if args.action == 'status':
            emit(state='stale' if owner else 'free', owner=owner and owner['owner'])
            return 0
        if args.action == 'reset':
            if owner:
                # Once the supervisor exits, a tag scan cannot account for
                # descendants that detached and replaced their environment.
                emit(state='stale', reason='fixture_cleanup_unverified', owner=owner['owner'])
                return 74
            emit(state='free')
            return 0
        if owner:
            emit(state='stale', reason='fixture_busy', owner=owner['owner'])
            return BUSY
        return run(args, state)


def cli():
    try:
        return main()
    except (OSError, ValueError, KeyError) as error:
        emit(state='error', reason='fixture_error', detail=str(error))
        return 74


if __name__ == '__main__':
    sys.exit(cli())
