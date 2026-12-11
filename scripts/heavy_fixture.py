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


def emit(**fields):
    print(json.dumps(fields), flush=True)


def tagged(token):
    marker = f'{TAG}={token}'.encode()
    for path in Path('/proc').iterdir():
        if not path.name.isdecimal():
            continue
        try:
            if path.stat().st_uid == os.getuid() and marker in (path / 'environ').read_bytes().split(b'\0'):
                yield int(path.name)
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            pass


def reap():
    while True:
        try:
            if os.waitpid(-1, os.WNOHANG)[0] == 0:
                return
        except ChildProcessError:
            return


def owned(token, supervisor=None):
    pids = set(tagged(token))
    if supervisor is not None:
        # A subreaper adopts detached children even if they clear their environment.
        pids.update(map(int, Path(f'/proc/{supervisor}/task/{supervisor}/children').read_text().split()))
    return pids


def clean(token, supervisor=None):
    for sig, duration in ((signal.SIGTERM, 1), (signal.SIGKILL, 3)):
        deadline = time.monotonic() + duration
        while time.monotonic() < deadline:
            reap()
            pids = owned(token, supervisor)
            if not pids:
                return True
            for pid in pids:
                try:
                    fd = os.pidfd_open(pid)
                    try:
                        if pid in owned(token, supervisor):
                            signal.pidfd_send_signal(fd, sig)
                    finally:
                        os.close(fd)
                except ProcessLookupError:
                    pass
            time.sleep(.04)
    reap()
    return not owned(token, supervisor)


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
        cleaned = clean(token, os.getpid())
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
                token = uuid.UUID(owner['token']).hex
                if not clean(token):
                    emit(state='stale', reason='fixture_cleanup_failed')
                    return 74
                state.unlink()
            emit(state='free')
            return 0
        if owner:
            emit(state='stale', reason='fixture_busy', owner=owner['owner'])
            return BUSY
        return run(args, state)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as error:
        emit(state='error', reason='fixture_error', detail=str(error))
        sys.exit(74)
