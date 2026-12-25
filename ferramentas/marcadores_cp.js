// Lê os marcadores das quatro séries do Campeonato de Portugal no Flashscore e escreve-os em JSON.
// Uso: NODE_PATH=$(npm root -g) node ferramentas/marcadores_cp.js /tmp/cp.json
const {chromium}=require('playwright'),fs=require('fs'),J=JSON.parse(fs.readFileSync(__dirname+'/../base/jogadores.json'));
(async()=>{const b=await chromium.launch(),p=await b.newPage({locale:'pt-PT',viewport:{width:1200,height:900}}),o={};
for(const [s,i] of Object.entries(J.series_fs)){await p.goto(`https://www.flashscore.pt/futebol/portugal/campeonato-de-portugal-serie-${s}/classificacoes/${i}/marcadores/`,{waitUntil:'domcontentloaded',timeout:20000}).catch(()=>0);await p.waitForSelector('.topScorers__row',{timeout:9000}).catch(()=>0);
 for(let k=0;k<4;k++){const m=await p.evaluate(()=>{const e=[...document.querySelectorAll('a,button,span')].find(e=>/^mostrar mais$/i.test(e.textContent.trim())&&e.closest('[class*=opScorers],#tournament-table'));if(e)e.click();return !!e});if(!m)break;await p.waitForTimeout(1200)}
 o[s]=await p.evaluate(()=>[...document.querySelectorAll('.topScorers__row')].map(r=>[r.innerText.split('\n').map(x=>x.trim()).filter(Boolean),[...r.querySelectorAll('a')].map(a=>a.getAttribute('href'))]));console.log('Série',s,o[s].length,'marcadores');await p.waitForTimeout(5000)}
if(Object.values(o).some(x=>x.length<20)){console.log('ERRO: lista incompleta, nada escrito');process.exitCode=1}else fs.writeFileSync(process.argv[2],JSON.stringify(o));await b.close()})()
