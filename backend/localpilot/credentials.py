"""Windows current-user DPAPI. No persistent plaintext credentials."""
import ctypes as c
from ctypes import wintypes as w
import json
import os
from pathlib import Path
from hashlib import sha256
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field
from .advisor import OpenAICompatibleProvider, Pricing

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT/"configs/providers.json"
STORE = ROOT/"data/cloud"


class Blob(c.Structure):
    _fields_=[("size",w.DWORD),("ptr",c.c_void_p)]


def protect(data, decrypt=False):
    buf=c.create_string_buffer(data)
    inp=Blob(len(data),c.addressof(buf))
    out=Blob()
    fn=c.windll.crypt32.CryptUnprotectData if decrypt else c.windll.crypt32.CryptProtectData
    if not fn(c.byref(inp),None,None,None,None,1,c.byref(out)):
        raise c.WinError()
    try:
        return c.string_at(out.ptr,out.size)
    finally:
        c.memset(out.ptr,0,out.size)
        c.windll.kernel32.LocalFree(c.c_void_p(out.ptr))


class Profile(BaseModel):
    model_config=ConfigDict(extra="forbid",allow_inf_nan=False)
    base: str
    model: str=Field(min_length=1,max_length=128)
    input: Decimal=Field(gt=0)
    output: Decimal=Field(gt=0)
    cached: Decimal=Field(gt=0)
    fx: Decimal=Field(default=Decimal(1),gt=0)

    def location(self):
        return STORE/(sha256(self.base.encode()).hexdigest()+".dpapi")

    def save(self,token):
        if not token.isascii() or not token.strip() or any(ch.isspace() for ch in token):
            raise ValueError("Invalid credential")
        STORE.mkdir(parents=True,exist_ok=True)
        tmp=self.location().with_suffix(".tmp")
        tmp.write_bytes(protect(token.encode()))
        tmp.replace(self.location())

    def client(self):
        token=protect(self.location().read_bytes(),True).decode()
        return OpenAICompatibleProvider(self.base,self.model,credential=token),Pricing(
            self.input,self.output,self.cached,self.fx)


def profiles():
    path=STORE/"providers.json"
    source=json.loads((path if path.exists() else CONFIG).read_text(encoding="utf-8-sig"))
    result={}
    for name,value in source["profiles"].items():
        p=Profile.model_validate(value)
        OpenAICompatibleProvider(p.base,p.model)
        result[name]=p
    return result


def selected():
    path=STORE/"active"
    if not path.exists():
        return None
    p=profiles().get(path.read_text(encoding="utf8").strip())
    return p if p and p.location().is_file() else None


def activate(name):
    if name!="off" and not profiles()[name].location().is_file():
        raise PermissionError("Configure the key first")
    STORE.mkdir(parents=True,exist_ok=True)
    path=STORE/"active"
    temp=path.with_suffix(".tmp")
    temp.write_text(name,encoding="utf8")
    temp.replace(path)


def configured():
    p=selected()
    if p:
        return p.model
    if all(os.getenv(k) for k in ("LP_PAID_HOST","LP_API_KEY","LP_CLOUD_BASE","LP_CLOUD_MODEL","LP_PRICE_INPUT","LP_PRICE_OUTPUT","LP_PRICE_CACHED")):
        return os.getenv("LP_CLOUD_MODEL")
    return None
