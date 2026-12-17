from concurrent.futures import ThreadPoolExecutor
import pytest
from benchmark import CASES, matches
from localpilot.policy import Ledger, Limits, route, sensitive


def test_cases():
    assert len(CASES)==20
    for group,_,expected in CASES:
        assert matches(group,expected,expected)
        assert not matches(group,"wrong",expected)


def test_policy():
    errors = ["timeout"]*2
    assert route("Economy",[])=="L1"
    assert route("Economy",errors,allowed=True)=="L3"
    assert route("Economy",errors,allowed=True,advised=True)=="L4"
    assert route("Local Only",errors,allowed=True)=="L5"
    assert route("Economy",errors,allowed=True,sensitive_data=sensitive("API_KEY=x"))=="L5"


def test_ledger(tmp_path):
    ledger = Ledger(tmp_path/"test.db",Limits(monthly_budget_cny=.5))
    def attempt(i):
        try:
            return ledger.reserve(str(i),250000)
        except PermissionError:
            return None
    with ThreadPoolExecutor(5) as pool:
        ids = list(filter(None,pool.map(attempt,range(10))))
    assert len(ids)==2
    ledger.settle(ids[0],100000,10,30,1)
    assert ledger.status()["monthly"]==.35
    assert ledger.status()["monthly_reserved_cny"]==.25
    assert ledger.status()["monthly_settled_estimate_cny"]==.1
    assert ledger.status()["monthly_tokens"]==dict(input=10,output=30,cached=1)
    with pytest.raises(ValueError):
        ledger.settle(ids[0],0,0,0,0)
    for value in [None,310000,-1]:
        with pytest.raises(PermissionError):
            ledger.reserve("a",value)


def test_monthly_stop_ratio_blocks_spend_at_configured_threshold(tmp_path):
    ledger = Ledger(tmp_path/"ratio.db", Limits(monthly_budget_cny=1, monthly_stop_ratio=.5))
    ledger.reserve("first", 250000)
    with pytest.raises(PermissionError, match="Budget exceeded"):
        ledger.reserve("second", 250001)
    ledger.reserve("second", 250000)
    with pytest.raises(PermissionError, match="Budget exceeded"):
        ledger.reserve("third", 1)
    assert ledger.status()["monthly_reserved_cny"] == .5
