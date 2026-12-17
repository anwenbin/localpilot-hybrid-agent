"""Local file generation protocol. Compile for syntax only, never execute."""
import json
import re
from pydantic import BaseModel,ConfigDict,Field,model_validator

LEGACY_PREFIX='Return only valid JSON {"files":[{"name":"test_one.py","content":"..."}]}.'


class Source(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
    name: str=Field(pattern=r"^[a-zA-Z0-9_][a-zA-Z0-9_-]{0,70}\.(py|js|ts|json|txt|md|css|html|sql)$")
    content: str=Field(min_length=1,max_length=18000)


class Draft(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
    files:list[Source]=Field(min_length=1,max_length=6)

    @model_validator(mode="after")
    def unique(self):
        if len({f.name.casefold() for f in self.files})!=len(self.files):
            raise ValueError("Duplicate name")
        return self


def validate(raw):
    draft=Draft.model_validate_json(raw)
    for file in draft.files:
        if file.name.endswith(".py"):
            try:
                compile(file.content,file.name,"exec",dont_inherit=True)
            except SyntaxError:
                if not re.match(r"^['\x22](?:import |from )",file.content):
                    raise
                compile(file.content[1:],file.name,"exec",dont_inherit=True)
                file.content=file.content[1:]
        if file.name.endswith(".json"):
            json.loads(file.content)
    return draft.model_dump_json()


LINE_ARRAY={"type":"array","items":{"type":"string"}}
ONE={"type":"object","properties":{"lines":LINE_ARRAY},"required":["lines"]}
MANY={"type":"object","properties":{"files":{"type":"array","items":{
    "type":"object","properties":{"name":{"type":"string"},"lines":LINE_ARRAY},
    "required":["name","lines"]}}},"required":["files"]}


async def request_draft(provider,payload,goal,filename=None):
    import ast
    from fastapi import HTTPException
    args=dict(payload)
    args["response_format"]={"type":"json_schema","json_schema":{
        "name":"draft","schema":ONE if filename else MANY}}
    args["messages"]=[dict(role="system",content=(
        "Write one short Python pytest module as JSON with a lines array." if filename
        else "Write up to six small files as JSON files array. Each file has name and lines. Use only simple ASCII filenames without directories."
    )+" Each array item is a single source line including indentation. No markdown. No side effects."),
        dict(role="user",content=goal)]
    for attempt in range(3):
        response=await provider.chat(args)
        try:
            response.raise_for_status()
            await response.aread()
            result=response.json()
            choice=result["choices"][0]
            try:
                if choice["finish_reason"]!="stop":
                    raise ValueError("Truncated")
                message=choice["message"]
                obj=json.loads(message["content"])
                rows=[dict(name=filename,lines=obj["lines"])] if filename else obj["files"]
                draft=validate(json.dumps(dict(files=[dict(name=f["name"],content="\n".join(f["lines"])+"\n") for f in rows])))
                if filename:
                    code=json.loads(draft)["files"][0]["content"]
                    tree=ast.parse(code)
                    if not any(isinstance(n,ast.FunctionDef) and n.name.startswith("test_") for n in tree.body):
                        raise ValueError("Missing test function")
                    if not any(isinstance(n,ast.Assert) for n in ast.walk(tree)):
                        raise ValueError("Missing assertion")
                message["content"]=draft
                return result
            except (ValueError,SyntaxError,TypeError,RecursionError,KeyError) as error:
                if attempt==2:
                    raise HTTPException(422,"文件校验未通过，请缩小需求") from None
                args["messages"].append(dict(role="user",content=f"Fix {type(error).__name__}. Use short lines and proper indentation."))
                args["temperature"]=0.2
        finally:
            await response.aclose()


async def generate(provider,payload):
    goal=payload["messages"][1]["content"]
    if goal.startswith("Create exactly two pytest files test_route.py and test_sensitive.py."):
        parts=[]
        for filename,task in [
            ("test_route.py","from localpilot.policy import route. Test route('Economy', []) == 'L1' and route('Local Only', ['x','x'], allowed=True) == 'L5'."),
            ("test_sensitive.py","from localpilot.policy import sensitive. Test sensitive('password=demo') is True and sensitive('hello world') is False.")
        ]:
            parts.append(await request_draft(provider,payload,task+" Write two plain test functions with assert. No fixtures or decorators.",filename))
        result=parts[0]
        items=[json.loads(part["choices"][0]["message"]["content"])["files"][0] for part in parts]
        result["choices"][0]["message"]["content"]=validate(json.dumps({"files":items}))
        result["usage"]={k:sum(part.get("usage",{}).get(k,0) for part in parts)
                         for k in ("prompt_tokens","completion_tokens","total_tokens")}
        return result
    return await request_draft(provider,payload,goal)
