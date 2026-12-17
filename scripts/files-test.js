const test=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs/promises'),path=require('node:path'),os=require('node:os');
const {parseFiles,save,propose}=require('../vscode-extension/files');
test('reject traversal and collisions',()=>{
 for(const name of ['../a.py','test/b.txt','C:\\x.py','aux.py','file.exe','.env','conftest.py','NUL.md']){
   assert.throws(()=>parseFiles(JSON.stringify({files:[{name,content:'demo'}]})));
 }
 assert.throws(()=>parseFiles('{"files":[{"name":"a.py","content":"1"},{"name":"A.py","content":"2"}]}'));
});
test('preview, retry and exclusive write',async t=>{
 const root=await fs.mkdtemp(path.join(os.tmpdir(),'localpilot-'));
 t.after(()=>fs.rm(root,{recursive:true,force:true}));
 let calls=0;
 const ask=async()=>({json:async()=>({choices:[{finish_reason:'stop',message:{content:++calls===1?'bad':'{"files":[{"name":"test_sample.py","content":"x=1"}]}'}}]})});
 const plan=await propose(root,'write a test','test',ask);
 assert.deepEqual(await fs.readdir(root),[]);
 const target=await save(plan);
 assert.equal(await fs.readFile(path.join(target,'test_sample.py'),'utf8'),'x=1');
 await assert.rejects(()=>save(plan));
 assert.equal(calls,2);
});
test('reject junction',async t=>{
 const root=await fs.mkdtemp(path.join(os.tmpdir(),'localpilot-'));
 t.after(()=>fs.rm(root,{recursive:true,force:true}));
 await fs.mkdir(path.join(root,'other'));
 await fs.symlink(path.join(root,'other'),path.join(root,'tests'),'junction');
 await assert.rejects(()=>save({root,directory:'localpilot-0123abcd',files:[{name:'demo.md',content:'x'}]}));
 assert.deepEqual(await fs.readdir(path.join(root,'other')),[]);
});
