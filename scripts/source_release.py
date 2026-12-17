"""Build a sanitized source-only snapshot from the Git index."""
from pathlib import Path
from dulwich.repo import Repo
import zipfile
import re
import hashlib

root=Path(__file__).resolve().parents[1]
repo=Repo(str(root))
stage=root/"data"/"public-0.6"
stage.mkdir(exist_ok=True,parents=True)
allowed={"backend","scripts","docs","configs","vscode-extension","examples",".github"}
archive=root/"data"/"localpilot-hybrid-agent-0.6.0-source.zip"
with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as bundle:
    for raw,entry in repo.open_index().items():
        name=raw.decode()
        path=Path(name)
        if name in {"HANDOFF.md","PROJECT_STATUS.md"}:
            continue
        reviewed=bool(re.fullmatch(r"tests/localpilot-(0784b532|1f96ed8c)/test_(route|sensitive)\.py",name))
        if path.is_absolute() or ".." in path.parts or (len(path.parts)>1 and path.parts[0] not in allowed and not reviewed):
            raise ValueError(name)
        if path.suffix not in {".py",".ps1",".cmd",".md",".js",".toml",".json",".lock",".svg",".yml",".yaml"} and path.name not in {"LICENSE",".gitignore"} and name!="vscode-extension/panel.html":
            raise ValueError(name)
        data=repo[entry.sha].data
        text=data.decode("utf-8-sig")
        if re.search(r"(?i)(?:[A-Z]:\\(?:users|测试)|sk-[a-z0-9_-]{18,}|gh[pousr]_[a-z0-9]{15,}|-----BEGIN [^-\n]*PRIVATE KEY|/chat/[a-z0-9]{12,})",text):
            raise ValueError("Private data in "+name)
        target=stage/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
        bundle.writestr(name,data)
with zipfile.ZipFile(archive) as check:
    assert not check.testzip()
    print(len(check.namelist()),"files",hashlib.sha256(archive.read_bytes()).hexdigest())
