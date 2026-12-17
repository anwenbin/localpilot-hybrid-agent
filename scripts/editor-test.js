const vscode = require('vscode');
const fs = require('node:fs');
const path = require('node:path');
exports.run = async () => {
  const ext = vscode.extensions.getExtension('localpilot-local.localpilot-ai');
  if(!ext) throw Error('Extension missing');
  const api=await ext.activate();
  await vscode.commands.executeCommand('localpilot.chat.focus');
  if(!ext.isActive)throw Error('Activation failed');
  const panel=await Promise.race([api.panelTest,new Promise((_,reject)=>setTimeout(()=>reject(Error('Panel timeout')),15000))]);
  if(!panel.includes('route('))throw Error('Panel did not display file');
  const list=(await api.inspect('/files')).result.split('\n');
  for(const entry of ['scripts/daily.ps1','backend/localpilot/api.py','vscode-extension/panel.html','tests/localpilot-1f96ed8c/test_route.py']){
    if(!list.includes(entry))throw Error('Missing '+entry);
  }
  if(list.some(x=>/^(data\/|\.runtime|\.venv\/)/.test(x)))throw Error('Private files listed');
  if(!(await api.inspect('/read tests/localpilot-1f96ed8c/test_route.py')).result.includes('route('))throw Error('Read failed');
  const file=path.join(__dirname,'../data/editor-'+require('node:crypto').randomUUID()+'.txt');
  fs.writeFileSync(file,'old',{flag:'wx'});
  const doc=await vscode.workspace.openTextDocument(file);
  await vscode.window.showTextDocument(doc);
  const change={doc,range:new vscode.Range(0,0,0,3),version:doc.version,replacement:'new'};
  await api.applyReviewedEdit(change);
  if(doc.getText()!=='new'||fs.readFileSync(file,'utf8')!=='old')throw Error('Edit mismatch');
  await require('node:assert').rejects(api.applyReviewedEdit(change));
  await vscode.commands.executeCommand('undo');
  if(doc.getText()!=='old')throw Error('Undo failed');
  const batchDir=await fs.promises.mkdtemp(path.join(__dirname,'../data/batch-'));
  const roots=[{path:batchDir,name:'Batch fixture'}];
  const workspace=require('../vscode-extension/workspace');
  const changes=require('../vscode-extension/changes');
  try{
    fs.writeFileSync(path.join(batchDir,'a.py'),'value = 1\n');
    const inventory=await workspace.index(roots);
    const batch=await changes.stage([{path:'a.py',find:'value = 1',replace:'value = 2'},
      {path:'test_a.py',create:'def test_value():\n    assert 2 == 2\n'}],inventory);
    await changes.apply(batch,roots);
    if(batch[0].document.getText()!=='value = 2\n'||!fs.readFileSync(path.join(batchDir,'test_a.py'),'utf8').includes('test_value'))
      throw Error('Batch apply mismatch');
    await changes.apply(batch,roots,true);
    if(batch[0].document.getText()!=='value = 1\n'||fs.existsSync(path.join(batchDir,'test_a.py')))
      throw Error('Batch undo mismatch');
  }finally{
    await fs.promises.rm(batchDir,{recursive:true,force:true});
  }
  const {pytestTask,run}=require('../vscode-extension/project-tests');
  const folder=vscode.workspace.workspaceFolders[0];
  const task=pytestTask(folder,path.join(folder.uri.fsPath,'.venv','Scripts','python.exe'),
    [path.join(folder.uri.fsPath,'backend','tests','test_policy.py')]);
  const report=await new Promise((resolve,reject)=>{
    const timeout=setTimeout(()=>reject(Error('pytest task timeout')),18000);
    run(task,result=>{clearTimeout(timeout);resolve(result)}).catch(error=>{clearTimeout(timeout);reject(error)});
  });
  if(!report.includes('退出码 0'))throw Error(report);
  fs.writeFileSync(path.join(__dirname,'../data/editor-test.txt'),'Activated, focused, '+panel.split('|')[0]+' menu options, webview read test passed, indexed '+list[0]+', reverted a multi-file batch and ran pytest with exit 0 '+ext.packageJSON.version);
};
