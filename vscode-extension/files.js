const fs = require('node:fs/promises');
const path = require('node:path');
const crypto = require('node:crypto');

const sample = [
  "Create exactly two pytest files test_route.py and test_sensitive.py.",
  "Import route and sensitive from localpilot.policy.",
  'Assert route("Economy", []) == "L1" and route("Local Only", ["x","x"], allowed=True) == "L5".',
  'Assert sensitive("password=demo") and not sensitive("hello world").',
  "Use separate test functions. No other imports or actions."
].join(" ");

function parseFiles(raw) {
  const value=JSON.parse(raw.trim().replace(/^ +/,'').replace(/^\x60{3}(?:json)?\s*/i,'').replace(/\s*\x60{3}$/,''));
  if(!Array.isArray(value.files)||!value.files.length||value.files.length>6) throw Error('请生成 1–6 个文件');
  const seen=new Set();
  for(const item of value.files){
    const {name,content}=item;
    if(typeof name!=='string'|| !/^[a-zA-Z0-9_][a-zA-Z0-9_-]{0,70}\.(py|js|ts|json|txt|md|css|html|sql)$/i.test(name)
       || /^(con|aux|prn|nul|com\d|lpt\d|conftest|sitecustomize|usercustomize)\./i.test(name)
       || seen.has(name.toLowerCase())) throw Error('文件名不安全或重名');
    seen.add(name.toLowerCase());
    if(typeof content!=='string'||!content.trim()||content.length>18000||/[\0\u202a-\u202e\u2066-\u2069]/.test(content))
      throw Error('文件内容无效');
    if(name.endsWith('.json')) JSON.parse(content);
  }
  return value.files.map(({name,content})=>({name,content}));
}

async function propose(root,goal,model,ask,signal){
  if(!goal.trim()||Buffer.byteLength(goal)>5500)throw Error('请填写简短的文件需求');
  const messages=[
    {role:'system',content:'Return only valid JSON {"files":[{"name":"test_one.py","content":"..."}]}. Each content is the full source string with escaped newlines. No markdown. Use 1 to 6 simple ASCII filenames, no folders, no side effects.'},
    {role:'user',content:goal}
  ];
  const directory='localpilot-'+crypto.randomBytes(4).toString('hex');
  for(let attempt=0;attempt<2;attempt++){
    const response=await ask('/v1/chat/completions',{model,messages,stream:false,reasoning_effort:'none',temperature:0,max_tokens:2048},null,signal);
    const choice=(await response.json()).choices[0];
    try {
      if(choice.finish_reason!=='stop')throw Error('内容未完整生成');
      const files=parseFiles(choice.message.content);
      if(goal===sample && !['test_route.py','test_sensitive.py'].every(n=>files.some(f=>f.name===n)))throw Error('未生成两个测试文件');
      return {root:await fs.realpath(root),directory,files,model};
    } catch(error) {
      if(attempt)throw Error('文件校验失败，请缩小需求后重试。'+error.message);
      messages.push({role:'user',content:'Retry with a valid JSON files array. Escape quotes and line breaks in each content string.'});
    }
  }
}

async function save(plan){
  const {root,directory,files}=plan;
  if(!/^localpilot-[a-f0-9]{8}$/.test(directory))throw Error('Invalid directory');
  parseFiles(JSON.stringify({files}));
  const parent=path.join(root,'tests');
  try { await fs.mkdir(parent); } catch(e){ if(e.code!=='EEXIST')throw e; }
  const check=async folder=>{
    if((await fs.lstat(folder)).isSymbolicLink() || await fs.realpath(folder)!==folder)
      throw Error('目标路径不可包含链接或联接');
  };
  await check(parent);
  const target=path.join(parent,directory);
  await fs.mkdir(target);
  for(const {name,content} of files){
    await check(target);
    await fs.writeFile(path.join(target,name),content,{encoding:'utf8',flag:'wx'});
  }
  return target;
}

module.exports={sample,parseFiles,propose,save};
