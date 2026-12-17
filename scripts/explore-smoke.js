// Live smoke test for the local Ollama route. Run from the project root.
const {explore}=require('../vscode-extension/explore');

async function main(){
  let rounds=0;
  const signal=AbortSignal.timeout(100000);
  const result=await explore({
    roots:[{path:process.cwd(),name:'LocalPilot'}],history:[],signal,
    input:'Find how Ledger.reserve enforces the monthly cap. Start by searching for monthly_stop_ratio. Cite the implementation and any relevant tests. Do not edit.',
    onRead:refs=>console.log('References',refs.map(ref=>ref.path+':'+ref.line).join(', ')),
    ask:async (prompt,{requireTool})=>{
      const {instruction,...context}=JSON.parse(prompt);
      const response=await fetch('http://127.0.0.1:18080/v1/chat/completions',{
        method:'POST',headers:{'Content-Type':'application/json'},signal,
        body:JSON.stringify({model:'qwen3.5:4b',max_tokens:900,reasoning_effort:'none',messages:[
          {role:'system',content:instruction+(requireTool?'\nThe first response must be a tool call only.':'')},
          {role:'user',content:JSON.stringify(context)}]})
      });
      if(!response.ok)throw Error(await response.text());
      const answer=(await response.json()).choices[0].message.content;
      console.log('Round',++rounds,answer.slice(0,170));
      return answer;
    }
  });
  console.log(result.answer);
  if(rounds<2||!result.answer.includes('policy.py'))process.exitCode=1;
}
main().catch(error=>{console.error(error);process.exitCode=1});
