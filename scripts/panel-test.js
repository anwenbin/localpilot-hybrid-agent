// Injected only into the isolated VS Code test host.
window.addEventListener('message',({data})=>{
  if(data.type==='models'){
    if(model.options.length===0||[...model.options].some(o=>o.value.includes('bge-m3')))throw Error('Bad model menu');
    input.value='/read tests/localpilot-1f96ed8c/test_route.py';
    $('send').click();
  }
  if(data.type==='delta'){
    if(!log.textContent.includes('本机文件工具'))throw Error('File tool origin not displayed');
    vscode.postMessage({action:'panelTest',text:model.options.length+'|'+log.textContent});
  }
});
act('init');
