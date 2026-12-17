from contextlib import closing
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


class Limits(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    monthly_budget_cny: float = Field(50, ge=0)
    daily_warning_cny: float = Field(3, ge=0)
    auto_approve_request_cny: float = Field(.30, ge=0)
    auto_approve_task_cny: float = Field(1, ge=0)
    monthly_warning_ratio: float = Field(.80, ge=0, le=1)
    monthly_stop_ratio: float = Field(1, ge=0, le=1)


def sensitive(text):
    return bool(re.search(r"(?i)(\.env\b|api[_ -]?key|password|secret|authorization|token\b|"
                          r"private key|sk-[\w-]+|(?:\d[ -]?){13,19}|客户|身份证|密码|://[^/ ]+:[^/ ]+@)", text))


def sensitive_workspace(text):
    # Inspect literal values and recognizable credentials while permitting common source identifiers.
    text = text.replace(r'\"', '"').replace(r"\n", "\n")
    return bool(re.search(
        r"(?i)(?:-{5}BEGIN [^\n]{0,50}PRIVATE KEY-----|\bsk-[\w-]{8,}|"
        r"\b(?:gh[pousr]_|github_pat_|xox[baprs]-)[\w-]{8,}|"
        r"\bbearer\s+[\w.~/+=-]{12,}|://[^/\s:]+:[^/\s@]+@|"
        r"\b(?:password|passwd|api[_ -]?key|secret|token)[\"']?\s*[:=]\s*(?:[\"'][^\s\"']+[\"']|[\w.-]+(?=[\s,;}]|$))|"
        r"(?:\d[ -]?){13,19}|客户|身份证|密码)", text))


def route(mode, failures, *, complex_task=False, sensitive_data=False, allowed=False, advised=False):
    if mode not in {"Local Only","Economy","Balanced","Performance"}:
        raise ValueError("mode")
    stalled = len(failures) >= 3 or (len(failures)>=2 and failures[-1]==failures[-2])
    if not stalled and not (complex_task and (mode=="Performance" or (mode=="Balanced" and failures))):
        return "L2" if failures or complex_task else "L1"
    if mode=="Local Only" or sensitive_data or not allowed:
        return "L5" if stalled else "L2"
    return "L4" if advised else "L3"


class Ledger:
    """Integer micro-CNY reservations. Unknown usage retains reservation."""
    def __init__(self, path, limits=None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.limits = limits or Limits()
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS spend(
                id TEXT PRIMARY KEY, task TEXT, day TEXT, cost INTEGER,
                settled INTEGER DEFAULT 0, input INTEGER, output INTEGER, cached INTEGER)""")

    def totals(self, db):
        today = datetime.now().date().isoformat()
        day, month = db.execute("""SELECT coalesce(sum(case when day=? then cost end),0),
            coalesce(sum(cost),0) FROM spend WHERE day LIKE ?""",(today,today[:7]+"%")).fetchone()
        return day,month

    def status(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN")
            d,m = self.totals(db)
            reserved,inputs,outputs,cached=db.execute("""
                SELECT coalesce(sum(CASE WHEN settled=0 THEN cost ELSE 0 END),0),
                       coalesce(sum(input),0),coalesce(sum(output),0),coalesce(sum(cached),0)
                FROM spend WHERE day LIKE ?""",(datetime.now().strftime("%Y-%m")+"%",)).fetchone()
        cfg = self.limits
        return dict(**cfg.model_dump(),unknown_price_policy="deny_auto",
                    monthly_reserved_cny=reserved/1e6,monthly_settled_estimate_cny=(m-reserved)/1e6,
                    monthly_tokens=dict(input=inputs,output=outputs,cached=cached),
                    daily=d/1e6,monthly=m/1e6,remaining=max(0,cfg.monthly_budget_cny-m/1e6),
                    warning=d>=cfg.daily_warning_cny*1e6 or m>=cfg.monthly_budget_cny*cfg.monthly_warning_ratio*1e6)

    def reserve(self, task, cost):
        if type(cost) is not int or cost<0:
            raise PermissionError("Unknown price")
        cfg = self.limits
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            _,month = self.totals(db)
            spent = db.execute("SELECT coalesce(sum(cost),0) FROM spend WHERE task=?",(task,)).fetchone()[0]
            cap = cfg.monthly_budget_cny*cfg.monthly_stop_ratio*1e6
            if month>=cap or month+cost>cap:
                raise PermissionError("Budget exceeded")
            if cost>cfg.auto_approve_request_cny*1e6 or spent+cost>cfg.auto_approve_task_cny*1e6:
                raise PermissionError("Approval required")
            key = uuid4().hex
            db.execute("INSERT INTO spend(id,task,day,cost) VALUES(?,?,?,?)",
                       (key,task,datetime.now().date().isoformat(),cost))
            return key

    def settle(self,key,cost,inputs,outputs,cached):
        if any(type(v) is not int or v<0 for v in (inputs,outputs,cached,cost)) or cached>inputs:
            raise ValueError("Invalid usage")
        with closing(sqlite3.connect(self.path)) as db, db:
            if not db.execute("""UPDATE spend SET cost=?,settled=1,input=?,output=?,cached=?
                WHERE id=? AND settled=0""",(cost,inputs,outputs,cached,key)).rowcount:
                raise ValueError("Unknown or settled")

