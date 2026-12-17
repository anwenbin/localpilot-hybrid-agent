const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const path=require('node:path');
const {query}=require('../vscode-extension/workspace');
test('workspace, nested ignores, edits, links, and multiple roots',async t=>{
  const dir=await fs.mkdtemp(path.resolve('data/workspace-'));
  t.after(()=>fs.rm(dir,{recursive:true,force:true}));
  const roots=[{path:dir,name:'一'}];
  await fs.mkdir(path.join(dir,'源码'));
  for(const [name,value] of Object.entries({'.env':'private','.runtime.key':'private','.gitignore':'ignored/**\n*.tmp','源码/.localpilotignore':'skip.txt','源码/skip.txt':'private','源码/demo.tmp':'private','源码/代码.rs':'hello\nuniqueFunction','demo.md':'hello'})){
    await fs.writeFile(path.join(dir,name),value);
  }
  await fs.symlink(path.join(dir,'源码'),path.join(dir,'link'),'junction');
  const list=(await query(roots,'/files')).result;
  assert.match(list,/源码\/代码.rs/);
  assert.doesNotMatch(list,/\.env|\.runtime|skip.txt|link\/|demo.tmp/);
  assert.match((await query(roots,'/search uniqueFunction')).result,/代码.rs:2/);
  assert.equal((await query(roots,'uniqueFunction')).sources[0].path,'源码/代码.rs');
  assert.match((await query(roots,'/read 源码/代码.rs 2-2')).result,/uniqueFunction/);
  const buffers=new Map([[path.join(await fs.realpath(dir),'demo.md'),'unsaved']]);
  assert.equal((await query(roots,'@demo.md',{buffers})).sources[0].text,'unsaved');
  await assert.rejects(query(roots,'/read ../demo.md'));
  await fs.writeFile(path.join(dir,'new.txt'),'new');
  assert.match((await query([...roots,{path:dir,name:'二'}],'/files')).result,/2-二\/new.txt/);
});
test('composer script parses',async()=>{
  const html=await fs.readFile('vscode-extension/panel.html','utf8');
  new (require('node:vm').Script)(html.match(/<script[^>]*>([\s\S]*?)<\/script>/)[1]);
});
