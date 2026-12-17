const vscode = require('vscode');
const fs = require('node:fs/promises');
const path = require('node:path');
const workspace = require('./workspace');

function whole(doc) {
  return new vscode.Range(doc.positionAt(0),doc.positionAt(doc.getText().length));
}

async function stage(proposals, inventory) {
  if(!Array.isArray(proposals)||!proposals.length||proposals.length>8)throw Error('请将改动缩小到 1–8 项');
  const records = new Map();
  for(const item of proposals){
    if(!item||typeof item.path!=='string'||item.path.length>250)throw Error('补丁路径无效');
    const name=item.path;
    const entry=inventory.entries.find(e=>e.name===name);
    let record=records.get(name);
    if(Object.hasOwn(item,'create')){
      const slash=name.lastIndexOf('/')+1;
      const dir=inventory.directories.get(name.slice(0,slash));
      const leaf=name.slice(slash);
      if(entry||record||!dir||!dir.allows(leaf)||!leaf||
        /[\\/:<>|?*"\x00-\x1f]|[. ]$/.test(leaf)||/^(?:con|nul|prn|aux|com[0-9]|lpt[0-9])(?:\.|$)/i.test(leaf))
        throw Error('无法新建 '+name);
      if(typeof item.create!=='string'||!item.create||Buffer.byteLength(item.create)>18000)throw Error('新文件内容无效');
      const uri=vscode.Uri.file(path.join(dir.dir,leaf));
      record={name,uri,before:null,after:item.create};
    }else{
      if(!entry||record?.before===null)throw Error('不可修改 '+name);
      if(!record){
        const disk=await workspace.read(entry);
        if(disk===null)throw Error('不可读取 '+name);
        const uri=vscode.Uri.file(entry.file);
        const document=await vscode.workspace.openTextDocument(uri);
        record={name,uri,disk,before:document.getText(),after:document.getText(),document,version:document.version};
      }
      if(typeof item.find!=='string'||!item.find||typeof item.replace!=='string'||Buffer.byteLength(item.replace)>18000)
        throw Error('补丁内容无效');
      const find=item.find.replace(/\r?\n/g,record.document.eol===vscode.EndOfLine.CRLF?'\r\n':'\n');
      const at=record.after.indexOf(find);
      if(at<0||record.after.indexOf(find,at+1)>=0)throw Error('无法唯一定位 '+name+' 的原文，请重新读取');
      record.after=record.after.slice(0,at)+item.replace.replace(/\r?\n/g,record.document.eol===vscode.EndOfLine.CRLF?'\r\n':'\n')+record.after.slice(at+find.length);
    }
    if(record.after.includes('\0'))throw Error('补丁包含无效字符');
    records.set(name,record);
  }
  const changes=[...records.values()].filter(r=>r.before!==r.after);
  if(new Set(changes.map(r=>r.uri.fsPath.toLowerCase())).size!==changes.length)throw Error('补丁指向了重复文件');
  if(!changes.length)throw Error('补丁未产生变化');
  return changes;
}

async function validate(changes, roots, reverting) {
  const inventory = await workspace.index(roots);
  for(const item of changes){
    const entry=inventory.entries.find(e=>e.name===item.name&&!path.relative(e.file,item.uri.fsPath));
    if(item.before===null&&!reverting){
      const slash=item.name.lastIndexOf('/')+1;
      const dir=inventory.directories.get(item.name.slice(0,slash));
      if(!dir||!dir.allows(item.name.slice(slash))||path.relative(dir.dir,path.dirname(item.uri.fsPath))||
         path.relative(dir.dir,await fs.realpath(dir.dir)))throw Error('新建目录发生变化');
      try{await fs.lstat(item.uri.fsPath);throw Error('文件已存在 '+item.name)}
      catch(error){if(error.code!=='ENOENT')throw error}
    }else{
      if(!entry)throw Error('路径已变化 '+item.name);
      const disk=await workspace.read(entry);
      if(disk===null)throw Error('不可访问 '+item.name);
      const doc=await vscode.workspace.openTextDocument(item.uri);
      const expected=reverting?item.applied:item.before;
      if(doc.getText()!==expected||(!reverting&&(doc.version!==item.version||disk!==item.disk))||
          (reverting&&disk!==item.appliedDisk&&disk!==expected))
        throw Error('文件已变化 '+item.name);
    }
  }
}

async function apply(changes, roots, reverting=false){
  await validate(changes,roots,reverting);
  const edit=new vscode.WorkspaceEdit();
  for(const item of changes){
    if(item.before===null){
      if(reverting)edit.deleteFile(item.uri);
      else edit.createFile(item.uri,{contents:Buffer.from(item.after),overwrite:false,ignoreIfExists:false});
    }else{
      const document=await vscode.workspace.openTextDocument(item.uri);
      edit.replace(item.uri,whole(document),reverting?item.before:item.after);
    }
  }
  if(!await vscode.workspace.applyEdit(edit))throw Error('编辑器未能完成这批改动，请检查差异');
  if(!reverting){
    for(const item of changes){
      const document=await vscode.workspace.openTextDocument(item.uri);
      item.applied=document.getText();
      item.appliedDisk=await fs.readFile(item.uri.fsPath,'utf8');
      if(item.appliedDisk.charCodeAt(0)===0xfeff)item.appliedDisk=item.appliedDisk.slice(1);
    }
  }
}

module.exports={stage,apply};
