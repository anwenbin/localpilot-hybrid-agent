import asyncio
from decimal import Decimal
import httpx
from localpilot.advisor import Pricing,MockAdvisor,consult
from localpilot.policy import Ledger


def test_cloud(tmp_path):
    calls=[]
    def mock(request):
        calls.append(request)
        return httpx.Response(200,json=dict(choices=[dict(message=dict(content="suggestion"))],
            usage=dict(prompt_tokens=20,completion_tokens=5,prompt_tokens_details=dict(cached_tokens=10))))
    ledger=Ledger(tmp_path/"mock.db")
    provider=MockAdvisor(mock)
    def send(mode,goal,price=Pricing(Decimal("2"),Decimal("4"),Decimal("1")),advised=False):
        return asyncio.run(consult(mode,"t",goal,["e","e"],provider,ledger,price,advised))
    assert send("Local Only","example")["level"]=="L5"
    assert send("Economy","example",None)["level"]=="L5"
    assert send("Economy","password=abc")["level"]=="L5"
    assert not calls
    assert send("Economy","example")==dict(level="L3",advice="suggestion",next="L2")
    assert ledger.status()["monthly"]==.00005
    assert send("Economy","example",advised=True)["level"]=="L4"
    assert len(calls)==2
