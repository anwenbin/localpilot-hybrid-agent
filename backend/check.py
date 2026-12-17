import asyncio
from localpilot.tools import Action,execute_tool

async def check():
    for name in ("git_status","git_diff","run_tests"):
        reply=await execute_tool(Action(name=name),"Development" if name!="run_tests" else "Agent")
        print(name,reply["success"],reply["error"],reply["stderr"][:180],reply["stdout"][-200:])
        if not reply["success"]:
            raise SystemExit(1)

if __name__=="__main__":
    asyncio.run(check())
