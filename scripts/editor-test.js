const vscode = require('vscode');
const fs = require('node:fs');
const path = require('node:path');
exports.run = async () => {
  const ext = vscode.extensions.getExtension('localpilot-local.localpilot-ai');
  if(!ext) throw Error('Extension missing');
  await ext.activate();
  await vscode.commands.executeCommand('localpilot.chat.focus');
  if(!ext.isActive)throw Error('Activation failed');
  fs.writeFileSync(path.join(__dirname,'../data/editor-test.txt'),'Activated and focused '+ext.packageJSON.version);
};
