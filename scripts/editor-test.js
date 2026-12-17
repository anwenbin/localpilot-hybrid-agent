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
  fs.writeFileSync(path.join(__dirname,'../data/editor-test.txt'),'Activated, focused, '+panel.split('|')[0]+' menu options, webview read test passed, indexed '+list[0]+', read tests, edited, blocked stale edit and undid '+ext.packageJSON.version);
};
