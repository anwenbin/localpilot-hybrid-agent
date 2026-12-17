import argparse
from localpilot.workspace import Workspace
from localpilot.tasks import ROOT

parser=argparse.ArgumentParser()
parser.add_argument("term")
args=parser.parse_args()
(ROOT/"data").mkdir(exist_ok=True)
ws=Workspace(ROOT,ROOT/"data"/"index.sqlite")
# Curated project files only, never recursively scan an arbitrary workspace.
paths=["backend/localpilot/"+name+".py" for name in ("system","workspace","advisor","provider","api","policy","tasks")]
ws.index(paths)
for path,text in ws.search(args.term):
    print(path,text)
