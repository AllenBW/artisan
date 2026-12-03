"""Tests for artisanlib/bean_plans.py: reading roast plans per bean."""

import json
from pathlib import Path

from artisanlib.bean_plans import BeanPlans, CUE_MAX, clean, describe, level_index, seconds, summary

PLAN = {
    'bean': 'Honduras  Pacavita Washed',
    'about': 'Washed, 1400-1700 m',
    'weight_g': 1200,
    'reference': '160 India Natural 26-10-24_2055 1028',
    'charge_et': 195,
    'dry_time': '5:45',
    'fcs_time': 525,
    'fcs_bt': 188,
    'dev_time': '2:15',
    'level': 'city',
    'cues': {'drying': 'Keep all three elements on.', 'cooling': 'not a phase', 'maillard': 'x' * 200},
}


def test_seconds() -> None:
    assert seconds('5:45') == 345
    assert seconds(' 12:05 ') == 725
    assert seconds(90) == 90
    assert seconds(90.5) == 90.5
    for bad in ('5:75', '5', 'soon', '', None, True, 0, -5, 3600, [345]):
        assert seconds(bad) is None


def test_level_index() -> None:
    assert level_index('City') == 1
    assert level_index(' full  city ') == 3
    assert level_index(2) == 2
    for bad in ('Vienna', 4, -1, True, None, 1.0):
        assert level_index(bad) is None


def test_clean() -> None:
    plan = clean(PLAN)
    assert plan is not None
    assert plan['bean'] == 'Honduras Pacavita Washed'
    assert plan['dry_time'] == 345
    assert plan['fcs_time'] == 525
    assert plan['dev_time'] == 135
    assert plan['drop_time'] == 660
    assert plan['level'] == 1
    assert plan['charge_et'] == 195
    assert plan['cues'] == {'drying': 'Keep all three elements on.', 'maillard': 'x' * CUE_MAX}
    assert summary(plan) == 'DRY 5:45 · FC 8:45 · drop 11:00 · City'
    lines = describe(plan)
    assert lines[0] == 'Washed, 1400-1700 m'
    assert lines[1] == ('Plan: 1200 g · charge at ET 195 · DRY END 5:45 · first crack 8:45 (BT ~188) · development 2:15'
        ' · DROP 11:00 · at City')
    assert lines[2] == 'Drying: Keep all three elements on.'


def test_clean_drops_what_is_not_plausible() -> None:
    assert clean({'about': 'no bean'}) is None
    assert clean({'bean': '   '}) is None
    plan = clean({'bean': 'B', 'charge_et': 'hot', 'fcs_bt': 5000, 'weight_g': True, 'dry_time': '99:99', 'level': 'Burnt',
        'cues': ['drying'], 'dtr_min': 25, 'dtr_max': 20, 'about': 5})
    assert plan == {'bean': 'B'}
    assert summary(plan) == ''
    assert not describe(plan)
    # the drop window needs both ends, in order
    assert 'dtr_min' not in (clean({'bean': 'B', 'dtr_min': 18}) or {})
    assert clean({'bean': 'B', 'dtr_min': 18, 'dtr_max': 22}) == {'bean': 'B', 'dtr_min': 18.0, 'dtr_max': 22.0}


def test_plans_file(tmp_path:Path) -> None:
    path = tmp_path / 'bean-plans.json'
    plans = BeanPlans(str(path))
    plans.refresh() # no file: no plans
    assert plans.beans() == []
    assert plans.for_bean('Honduras Pacavita Washed') is None
    # with a byte order mark, as an editor on Windows may write it; the first plan of a bean counts
    path.write_text(json.dumps({'plans': [PLAN, {'bean': 'honduras pacavita washed', 'level': 'Full City'}, 'junk', {'bean': 'Other'}]}),
        encoding='utf-8-sig')
    assert plans.for_bean('Honduras Pacavita Washed') is None # not read until asked to
    plans.refresh()
    assert plans.beans() == ['Honduras Pacavita Washed', 'Other']
    found = plans.for_bean('  honduras pacavita   WASHED ')
    assert found is not None
    assert found['level'] == 1
    assert plans.for_bean('') is None
    assert plans.for_bean('India Natural') is None
    # a file that is not JSON leaves no plans, and does not raise
    path.write_text('{"plans": [', encoding='utf-8')
    plans.refresh()
    assert plans.beans() == []
    # a bare list of plans is read too
    path.write_text(json.dumps([{'bean': 'Listed', 'dev_time': '2:00'}]), encoding='utf-8')
    plans.refresh()
    assert plans.for_bean('listed') == {'bean': 'Listed', 'dev_time': 120.0}
    path.unlink()
    plans.refresh()
    assert plans.beans() == []
