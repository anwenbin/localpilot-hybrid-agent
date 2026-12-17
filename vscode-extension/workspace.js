const fs=require('node:fs/promises');
const path=require('node:path');
const ignore=require('./vendor/ignore');
const blocked=/^(?:\.git|\.svn|\.hg|\.venv|node_modules|__pycache__|\.ssh|\.aws|\.gnupg|\.env.*|\.runtime.*|\.npmrc|\.netrc|\.pypirc|id_(rsa|ecdsa|ed25519).*|.*(?:credential[s]?|secrets?)(?:\.json|\.ya?ml|\.ini|\.toml)?|.*\.(?:pem|key|pfx|p12|dpapi|sqlite\d*|db|kdbx))$/i;

async function index(roots,signal){
  const entries=[];
  const directories=new Map();
  let skipped=0;
  for(const [i,folder] of roots.entries()){
    const root=await fs.realpath(folder.path);
    const prefix=roots.length===1?'':(i+1)+'-'+folder.name+'/';
    async function walk(dir,rel,rules){
      signal?.throwIfAborted();
      const children=await fs.readdir(dir,{withFileTypes:true}).catch(()=>{skipped++;return []});
      for(const name of ['.gitignore','.localpilotignore']){
        if(children.some(c=>c.name===name&&c.isFile())){
          const data=await read({root,file:path.join(dir,name)});
          if(data===null)throw Error('无法安全读取 '+rel+name);
          rules=[...rules,{base:rel.length,matcher:ignore().add(data)}];
        }
      }
      directories.set(prefix+rel,{root,dir,allows:name=>!blocked.test(name)&&
        !rules.some(r=>r.matcher.ignores((rel+name).slice(r.base)))});
      for(const c of children){
        if(blocked.test(c.name)||c.isSymbolicLink()||(!c.isFile()&&!c.isDirectory()))continue;
        const key=rel+c.name+(c.isDirectory()?'/':'');
        if(rules.some(r=>r.matcher.ignores(key.slice(r.base))))continue;
        const file=path.join(dir,c.name);
        if(c.isDirectory())await walk(file,key,rules);
        else entries.push({name:prefix+key,file,root});
      }
    }
    await walk(root,'',[]);
  }
  return {entries,skipped,directories};
}

async function read({root,file},buffers){
  try{
    const real=await fs.realpath(file);
    if(path.relative(file,real)||path.relative(root,real).startsWith('..'+path.sep))return null;
    const stat=await fs.lstat(file);
    if(!stat.isFile()||stat.nlink!==1||stat.size>1024*1024)return null;
    const text=buffers?.get(file)??new TextDecoder('utf8',{fatal:true}).decode(await fs.readFile(file));
    return text.includes('\0')||text.length>1048576?null:text;
  }catch{return null}
}

async function query(roots,input,{active,buffers,signal,inventory}={}){
  const {entries,skipped}=inventory??await index(roots,signal);
  const names=entries.map(e=>e.name);
  const manifest=names.length+' 个文件'+(skipped?'，'+skipped+' 个目录不可访问':'')+'\n'+names.join('\n');
  if(/^\/files$|^(?:请|帮我|看一下|列出|展示|查看|告诉我|显示)*(?:当前|这个|整个|本|我的)?(?:项目|工作区|仓库|工程)(?:里|中|的|下)*(?:都有哪些文件|有哪些文件|所有文件|全部文件|文件列表|目录结构|结构|文件树)[？?。!！]*$/i.test(input))
    return {result:manifest};
  if(/(能否|可以|能|是否).{0,6}(看|读|访问).{0,15}(所有|全部)文件[吗么？?]*$/.test(input))
    return {result:'可见的工作区文件如下。忽略项、密钥、链接已过滤，二进制和超大文件只列路径。\n'+manifest};
  const direct=input.match(/^\/read\s+(.+?)(?:\s+(\d+)(?:-(\d+))?)?$/i);
  if(direct){
    const e=entries.find(e=>e.name===direct[1].replaceAll('\\','/'));
    if(!e)throw Error('未找到可读路径，请用 /files 检查');
    const body=await read(e,buffers);
    if(body===null)throw Error('无法读取该文件，请检查编码、大小或链接');
    const lines=body.split('\n'), from=Math.max(1,+direct[2]||1),to=Math.min(lines.length,+direct[3]||Infinity,from+399);
    if(from>to)throw Error('行号超出文件范围');
    return {result:e.name+' · '+from+'–'+to+' / '+lines.length+'\n'+lines.slice(from-1,to).join('\n'),
      locations:[{path:e.name,line:from}]};
  }
  const term=input.match(/^\/search\s+(.+)$/i)?.[1]?.toLowerCase();
  const q=input.replaceAll('\\','/').toLowerCase();
  const words=[...new Set(q.match(/[a-z_$][\w$-]{2,}|[\u4e00-\u9fff]{2,}/g)||[])].slice(0,24);
  const hits=[],locations=[],ranked=[];
  const explicit=entries.filter(e=>{
    const marker='@'+e.name.toLowerCase();
    const at=q.indexOf(marker);
    return at>=0&&!/[\w./-]/.test(q[at+marker.length]||'');
  });
  if(!term&&/(^|\s)@[^\s]+/.test(q)&&!explicit.length)throw Error('未找到引用，请用 @ 选择文件');
  const mentioned=entries.filter(e=>q.includes(e.name.toLowerCase()));
  const pool=term?entries:explicit.length?explicit:mentioned.length?mentioned:entries;
  let missed=0,count=0,cursor=0;
  async function worker(){
    while(cursor<pool.length){
      signal?.throwIfAborted();
      const e=pool[cursor++],name=e.name.toLowerCase();
      const exact=q.includes(name),named=q.includes(path.posix.basename(name));
      const body=await read(e,buffers);
      if(body===null){if(explicit.includes(e))throw Error('无法读取 '+e.name);missed++;continue}
      const lower=body.toLowerCase();
      if(term){
        if(lower.includes(term))body.split('\n').forEach((line,i)=>{
          const p=line.toLowerCase().indexOf(term);
          if(p<0)return;
          if(++count<=200){
            hits.push(e.name+':'+(i+1)+'  '+line.slice(Math.max(0,p-80),p+160));
            locations.push({path:e.name,line:i+1});
          }
        });
        continue;
      }
      let score=exact?1000:named?500:e.file===active?50:0,at=-1,best=0;
      for(const word of words){
        if(name.includes(word))score+=15;
        const p=lower.indexOf(word);
        if(p>=0){
          score+=Math.min(word.length,12);
          if(word.length>best){best=word.length;at=p}
        }
      }
      if(!score&&/项目|仓库|架构|工程|project/.test(q)&&/^(readme\.md|package\.json|pyproject\.toml)$/.test(name))score=1;
      if(score){
        const start=Math.max(0,at-350);
        const line=1+(body.slice(0,start).match(/\n/g)||[]).length;
        ranked.push({name:e.name,score,line,text:body.slice(start,start+4000)});
        ranked.sort((a,b)=>b.score-a.score||a.name.localeCompare(b.name));
        ranked.length=Math.min(8,ranked.length);
      }
    }
  }
  await Promise.all(Array.from({length:6},worker));
  if(term)return {result:count+' 处匹配（最多显示 200 处），跳过 '+missed+' 个不可读文件\n'+hits.sort().join('\n'),locations};
  const sources=[];
  let remaining=5900;
  for(const item of ranked.slice(0,6)){
    if(remaining<180)break;
    const text=Buffer.from(item.text).subarray(0,Math.min(remaining,item.score>=500?3200:1500)).toString().replace(/\ufffd$/,'');
    sources.push({path:item.name,line:item.line,text});
    remaining-=Buffer.byteLength(text);
  }
  return {sources,total:names.length,paths:names.slice(0,80).join('\n').slice(0,1600)};
}
module.exports={index,query,read,blocked};
