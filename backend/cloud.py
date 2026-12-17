"""Interactive local CLI. Never accept secrets via arguments."""
import argparse
import asyncio
from getpass import getpass
from uuid import uuid4
import os
import sys
import httpx
from localpilot.credentials import profiles,activate,selected,ROOT
from localpilot.policy import Ledger,Limits
from localpilot.advisor import consult


async def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["list","set","use","off","test"])
    parser.add_argument("profile",nargs="?",default="flash")
    args=parser.parse_args()
    if args.command=="list":
        for key,p in profiles().items():
            print(key,p.model,p.base,"configured" if p.location().is_file() else "missing")
        print("Active:",selected().model if selected() else "none")
    elif args.command=="off":
        activate("off")
    elif args.command=="test":
        profile=selected()
        if not profile:
            raise SystemExit("No configured profile. Run configure-deepseek.cmd first.")
        client,prices=profile.client()
        ledger=Ledger(ROOT/"data/tasks.sqlite",Limits.model_validate_json(os.getenv("LP_LIMITS","{}")))
        response=await consult("Economy","probe-"+uuid4().hex,"Reply with only OK.",["probe"]*2,client,ledger,prices)
        if not response.get("advice"):
            raise SystemExit("Empty reply. Check provider usage.")
        print("Provider replied:",profile.model,"Monthly CNY (estimated):",ledger.status()["monthly"])
    else:
        profile=profiles()[args.profile]
        print("Target:",profile.base,profile.model)
        if args.command=="set":
            if not sys.stdin.isatty():
                raise SystemExit("Interactive terminal required.")
            profile.save(getpass("API Key (hidden): ").strip())
        activate(args.profile)
        print("Active:",profile.model,"New tasks will use this profile when explicitly enabled.")


if __name__=="__main__":
    try:
        asyncio.run(main())
    except httpx.HTTPStatusError as e:
        raise SystemExit("Provider HTTP error "+str(e.response.status_code))
    except Exception as e:
        raise SystemExit("Configuration or request failed: "+type(e).__name__)
