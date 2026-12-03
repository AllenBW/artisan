#
# ABOUT
# Roast plans per bean: what to aim for with a bean before there is a roast of it to compare with (and after, for
# what a past roast does not say: the roast level to drop at, a cue for the phase). Read from 'bean-plans.json' in
# the roast folder; QSettings 'RoastAssist/beanPlans' overrides the path.
#
#   {"plans": [{
#     "bean": "Honduras Pacavita Washed",          the bean as chosen in the roast setup
#     "about": "Washed, 1400-1700 m, ...",         shown in the roast setup
#     "weight_g": 1200,                            the batch size the plan is for
#     "reference": "160 India Natural 26-10-24_2055 1028",   a past roast to load as the background
#     "charge_et": 195,                            ET to charge at
#     "dry_time": "5:45", "fcs_time": "8:45",      after CHARGE, as m:ss or seconds
#     "fcs_bt": 188,                               BT at which first crack is expected
#     "dev_time": "2:15",                          first crack to DROP
#     "dtr_min": 20, "dtr_max": 25,                the drop window, in % of the roast time (both or neither)
#     "level": "City",                             the roast level to drop at (Half City, City, City+, Full City)
#     "cues": {"preheat": "...", "drying": "...", "maillard": "...", "development": "..."}
#   }]}
#
# Only "bean" is required. The guide takes its targets from a background roast of the same bean if one is loaded,
# else from the plan, else from the roasts of a similar batch size.
#
# The file is read when Artisan starts and each time the roast setup opens, never while the guide runs: the roast
# folder may be on a network or cloud drive.

# LICENSE
# This program or module is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import os
import re
import json
import logging
import threading
from typing import Final, Any

from artisanlib.roast_history import normalize_bean
from artisanlib.roast_level import ROAST_LEVELS

_log: Final[logging.Logger] = logging.getLogger(__name__)

FILE_NAME: Final[str] = 'bean-plans.json'
MAX_BYTES: Final[int] = 200_000 # a larger file is not a list of plans
BEAN_MAX: Final[int] = 80 # characters
ABOUT_MAX: Final[int] = 200
CUE_MAX: Final[int] = 70 # two lines of the guide
PHASES: Final[tuple[str, ...]] = ('preheat', 'drying', 'maillard', 'development')
TIMES: Final[tuple[str, ...]] = ('dry_time', 'fcs_time', 'dev_time')
# number: (lowest, highest) value taken
NUMBERS: Final[dict[str, tuple[float, float]]] = {'weight_g': (50, 100000), 'charge_et': (50, 600), 'fcs_bt': (100, 600),
    'dtr_min': (1, 60), 'dtr_max': (1, 60)}


def mmss(value:float|None) -> str:
    if value is None:
        return '--:--'
    s = max(0, int(round(value)))
    return f'{s // 60}:{s % 60:02d}'


def seconds(value:Any) -> float|None:
    """A time as seconds, from seconds or 'm:ss'; None if it is neither, or not within an hour."""
    if isinstance(value, str):
        m = re.fullmatch(r'\s*(\d{1,2}):([0-5]\d)\s*', value)
        if m is None:
            return None
        value = int(m.group(1)) * 60 + int(m.group(2))
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if 0 < value < 3600 else None


def text(value:Any, limit:int) -> str:
    return ' '.join(str(value).split())[:limit] if isinstance(value, str) else ''


def level_index(value:Any) -> int|None:
    """The index into ROAST_LEVELS of a level given by name ('City+') or index."""
    if isinstance(value, str):
        names = [name.lower() for name in ROAST_LEVELS]
        name = ' '.join(value.split()).lower()
        return names.index(name) if name in names else None
    if isinstance(value, int) and not isinstance(value, bool) and 0 <= value < len(ROAST_LEVELS):
        return value
    return None


def clean(raw:dict[str, Any]) -> dict[str, Any]|None:
    """A plan as the guide uses it: times in seconds, the level as an index, texts cut to length, and nothing that is
    not a plausible value. None without a bean."""
    bean = text(raw.get('bean'), BEAN_MAX)
    if not bean:
        return None
    plan:dict[str, Any] = {'bean': bean}
    for key, limit in (('about', ABOUT_MAX), ('reference', 120)):
        value = text(raw.get(key), limit)
        if value:
            plan[key] = value
    for key, (low, high) in NUMBERS.items():
        number = raw.get(key)
        if isinstance(number, (int, float)) and not isinstance(number, bool) and low <= number <= high:
            plan[key] = float(number)
    if not ('dtr_min' in plan and 'dtr_max' in plan and plan['dtr_min'] < plan['dtr_max']):
        plan.pop('dtr_min', None)
        plan.pop('dtr_max', None)
    for key in TIMES:
        s = seconds(raw.get(key))
        if s is not None:
            plan[key] = s
    if 'fcs_time' in plan and 'dev_time' in plan:
        plan['drop_time'] = plan['fcs_time'] + plan['dev_time']
    level = level_index(raw.get('level'))
    if level is not None:
        plan['level'] = level
    cues = raw.get('cues')
    if isinstance(cues, dict):
        kept = {phase: text(cues.get(phase), CUE_MAX) for phase in PHASES}
        kept = {phase: cue for phase, cue in kept.items() if cue}
        if kept:
            plan['cues'] = kept
    return plan


def summary(plan:dict[str, Any]) -> str:
    """The plan on one line: 'DRY 5:45 · FC 8:45 · drop 11:00 · City'."""
    parts = [f'{label} {mmss(plan[key])}' for label, key in (('DRY', 'dry_time'), ('FC', 'fcs_time'), ('drop', 'drop_time')) if key in plan]
    if 'level' in plan:
        parts.append(ROAST_LEVELS[plan['level']])
    return ' · '.join(parts)


def describe(plan:dict[str, Any]) -> list[str]:
    """The plan in full, a line each for what it is, its targets and the cue of each phase (roast setup)."""
    lines = []
    if plan.get('about'):
        lines.append(plan['about'])
    targets = []
    if 'weight_g' in plan:
        targets.append(f"{plan['weight_g']:.0f} g")
    if 'charge_et' in plan:
        targets.append(f"charge at ET {plan['charge_et']:.0f}")
    if 'dry_time' in plan:
        targets.append(f"DRY END {mmss(plan['dry_time'])}")
    if 'fcs_time' in plan:
        targets.append(f"first crack {mmss(plan['fcs_time'])}" + (f" (BT ~{plan['fcs_bt']:.0f})" if 'fcs_bt' in plan else ''))
    if 'dev_time' in plan:
        targets.append(f"development {mmss(plan['dev_time'])}")
    if 'drop_time' in plan:
        targets.append(f"DROP {mmss(plan['drop_time'])}")
    if 'level' in plan:
        targets.append(f"at {ROAST_LEVELS[plan['level']]}")
    if targets:
        lines.append('Plan: ' + ' · '.join(targets))
    for phase in PHASES:
        cue = plan.get('cues', {}).get(phase)
        if cue:
            lines.append(f'{phase.capitalize()}: {cue}')
    return lines


def default_path(history_folder:str) -> str:
    from PyQt6.QtCore import QSettings # pylint: disable=import-outside-toplevel
    stored = str(QSettings().value('RoastAssist/beanPlans', '', type=str) or '')
    if stored:
        return stored
    folder = history_folder if history_folder and os.path.isdir(history_folder) else os.path.expanduser('~')
    return os.path.join(folder, FILE_NAME)


class BeanPlans:
    """The plans of a file, by bean. for_bean() and beans() answer from memory; refresh() reads the file if it changed."""

    def __init__(self, path:str) -> None:
        self.path = path
        self.lock = threading.Lock()
        self.plans:dict[str, dict[str, Any]] = {} # normalized bean name -> plan
        self.key:tuple[int, int]|None = None # size and modification time of the file as read

    def refresh(self) -> None:
        with self.lock:
            try:
                st = os.stat(self.path)
                key:tuple[int, int]|None = (st.st_size, st.st_mtime_ns)
            except OSError:
                key = None
            if key == self.key:
                return
            plans:dict[str, dict[str, Any]] = {}
            if key is not None and key[0] <= MAX_BYTES:
                try:
                    with open(self.path, encoding='utf-8-sig') as f: # an editor may have put a byte order mark first
                        data = json.load(f)
                    rows = data.get('plans') if isinstance(data, dict) else data
                    for raw in rows if isinstance(rows, list) else []:
                        plan = clean(raw) if isinstance(raw, dict) else None
                        if plan is not None:
                            plans.setdefault(normalize_bean(plan['bean']), plan) # the first plan of a bean counts
                except Exception as e: # pylint: disable=broad-except
                    _log.info('bean plans not read (%s): %s', self.path, e)
            self.plans = plans
            self.key = key

    def beans(self) -> list[str]:
        return [plan['bean'] for plan in self.plans.values()]

    def for_bean(self, bean:str) -> dict[str, Any]|None:
        return self.plans.get(normalize_bean(bean)) if bean else None
