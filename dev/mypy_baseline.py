"""Runs mypy on src/ and fails only on errors that aren't in the baseline (dev/mypy-baseline.txt).

Upstream Artisan isn't mypy-clean with the pinned mypy and PyQt6 versions (its own CI's mypy fails too), so a plain
mypy run would always fail here. The baseline lists upstream's errors without line numbers, so code moving around
doesn't matter; an error that is new, or that appears more often than before, fails the check. That is what catches
our own regressions, such as a call to an upstream function whose signature changed.

mypy runs for Linux (as in CI) on every machine, so the result is the same locally and in CI.

Usage (from the repository root, in the dev environment):
  python dev/mypy_baseline.py            # check
  python dev/mypy_baseline.py --update   # write the baseline anew, eg. after merging upstream
"""

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BASELINE = REPO / 'dev' / 'mypy-baseline.txt'
ERROR = re.compile(r'^(?P<path>[^:]+):\d+: error: (?P<message>.*)$')


def current_errors() -> tuple[Counter[str], dict[str, list[str]]]:
    out = subprocess.run([sys.executable, '-m', 'mypy', '--platform', 'linux', '--no-pretty', '--no-error-summary'],
        cwd=REPO / 'src', capture_output=True, text=True, encoding='utf-8', check=False)
    if out.returncode not in (0, 1): # 2: mypy itself failed (bad config, crash)
        sys.exit(f'mypy failed to run (exit {out.returncode}):\n{out.stdout}{out.stderr}')
    keys: Counter[str] = Counter()
    lines: dict[str, list[str]] = {}
    for line in out.stdout.splitlines():
        m = ERROR.match(line)
        if m:
            key = f"{m['path'].replace(chr(92), '/')}: {m['message']}"
            keys[key] += 1
            lines.setdefault(key, []).append(line)
    return keys, lines


def main() -> None:
    errors, lines = current_errors()
    if '--update' in sys.argv[1:]:
        BASELINE.write_text(''.join(f'{key}\n' for key in sorted(errors.elements())), encoding='utf-8')
        print(f'{BASELINE.relative_to(REPO)}: {sum(errors.values())} errors')
        return
    baseline = Counter(BASELINE.read_text(encoding='utf-8').splitlines()) if BASELINE.exists() else Counter()
    new = errors - baseline
    fixed = baseline - errors
    if fixed:
        print(f'{sum(fixed.values())} baselined errors are gone; run with --update to drop them from the baseline.')
    if new:
        print(f'{sum(new.values())} new mypy errors (not in {BASELINE.relative_to(REPO)}):')
        for key, count in sorted(new.items()):
            for line in lines[key][-count:]:
                print(f'  src/{line}')
        sys.exit(1)
    print(f'mypy: no new errors ({sum(errors.values())} known, in the baseline)')


if __name__ == '__main__':
    main()
