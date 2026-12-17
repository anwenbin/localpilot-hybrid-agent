"""Deterministic, fixed actions only. No model-generated command line."""
import asyncio
import sys
import time
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from .tasks import ROOT, read_source
from .system import status


class Action(BaseModel):
    model_config = ConfigDict(extra="forbid",strict=True)
    name: Literal["read_file","list_directory","search_files","search_text","get_system_status",
                  "get_gpu_status","git_status","git_diff","run_tests","run_terminal"]
    argument: str = Field("",max_length=240)


async def execute_tool(action, permission="ReadOnly"):
    start=time.monotonic()
    result=dict(success=False,value=None,stdout="",stderr="",error=None,manual=False)
    try:
        if permission not in ("ReadOnly","Development","Agent","Deployment"):
            raise PermissionError()
        name,arg=action.name,action.argument
        files=["backend/localpilot/"+p.name for p in (ROOT/"backend/localpilot").glob("*.py")]
        if name=="read_file":
            result["value"]=read_source(ROOT,arg)
        elif name in ("list_directory","search_files"):
            result["value"]=[p for p in files if arg in p]
        elif name=="search_text":
            if not arg:
                raise ValueError()
            result["value"]=[(p,n) for p in files for n,line in
                             enumerate(read_source(ROOT,p).splitlines(),1) if arg in line][:50]
        elif name in ("get_system_status","get_gpu_status"):
            snapshot=await asyncio.to_thread(status)
            result["value"]=snapshot if name=="get_system_status" else snapshot["gpu"]
        else:
            if name in ("run_tests","run_terminal") and permission not in ("Agent","Deployment"):
                raise PermissionError()
            commands={"git_status":["-m","dulwich","status"],"git_diff":["-m","dulwich","diff"],
                      "run_tests":["-m","pytest","-q"],"run_terminal":["--version"]}
            if arg and not (name=="run_terminal" and arg=="python --version"):
                raise PermissionError()
            proc=await asyncio.create_subprocess_exec(sys.executable,*commands[name],cwd=ROOT,
                       stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE)
            try:
                out,err=await asyncio.wait_for(proc.communicate(),timeout=60)
            finally:
                if proc.returncode is None:
                    proc.kill()
                    await proc.wait()
            result.update(stdout=out[:8000].decode(errors="replace"),stderr=err[:4000].decode(errors="replace"))
            if proc.returncode:
                raise RuntimeError("Nonzero exit")
        result["success"]=True
    except Exception as e:
        result.update(error=type(e).__name__,manual=True)
    result["duration"]=time.monotonic()-start
    return result
