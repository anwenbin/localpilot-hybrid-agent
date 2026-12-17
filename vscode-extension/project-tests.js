const vscode = require('vscode');
const fs = require('node:fs/promises');
const path = require('node:path');
const workspace = require('./workspace');

async function choose(roots) {
  const tasks=await vscode.tasks.fetchTasks();
  const choices=tasks.filter(task=>task.scope&&typeof task.scope==='object'&&
      roots.some(root=>root.path===task.scope.uri.fsPath))
    .map(task=>({label:task.name,description:task.scope.name,task}));
  const inventory=await workspace.index(roots);
  for(const root of roots){
    const executable=path.join(root.path,'.venv',process.platform==='win32'?'Scripts/python.exe':'bin/python');
    if(!await fs.stat(executable).then(info=>info.isFile(),()=>false))continue;
    choices.unshift({label:'pytest · 选择项目测试文件…',description:root.name,root,executable});
  }
  const picked=await vscode.window.showQuickPick(choices,{placeHolder:'选择本机运行的测试任务'});
  if(!picked)return null;
  if(picked.task)return picked.task;
  const root=await fs.realpath(picked.root.path);
  const files=inventory.entries.filter(e=>e.root===root&&/(?:^|\/)(?:test_[^/]+|[^/]+_test)\.py$/.test(e.name));
  const selected=await vscode.window.showQuickPick(files.map(e=>({label:e.name,entry:e})),
      {canPickMany:true,placeHolder:'选择要运行的 pytest 文件'});
  if(!selected?.length)return null;
  if(!await vscode.window.showWarningMessage('运行选中的项目测试？',
      {modal:true,detail:selected.map(e=>e.label).join('\n')},'运行'))return null;
  const folder=vscode.workspace.getWorkspaceFolder(vscode.Uri.file(picked.root.path));
  if(!folder)return null;
  return pytestTask(folder,picked.executable,selected.map(e=>e.entry.file));
}

function pytestTask(folder, executable, files) {
  const args=['-m','pytest','-q','--',...files];
  return new vscode.Task({type:'localpilot-pytest'},folder,'pytest · '+files.length+' 个文件','LocalPilot',
    new vscode.ProcessExecution(executable,args,{cwd:folder.uri.fsPath}),[]);
}

async function run(task, notify) {
  const stopped = vscode.tasks.onDidEndTaskProcess(event=>{
    if(event.execution.task!==task && (event.execution.task.name!==task.name||
      event.execution.task.source!==task.source||event.execution.task.scope?.uri?.fsPath!==task.scope?.uri?.fsPath))return;
    stopped.dispose();
    notify(event.exitCode===0?'测试任务成功（退出码 0）。详见任务终端。':
      '测试任务结束（退出码 '+(event.exitCode??'未知')+'）。详见任务终端。');
  });
  try {
    await vscode.tasks.executeTask(task);
  } catch(error) {
    stopped.dispose();
    throw error;
  }
}

module.exports={choose,run,pytestTask};
