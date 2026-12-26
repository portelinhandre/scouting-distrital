/* Gera o scouting de uma equipa em PDF ou PowerPoint, no próprio browser.
   As duas versões usam os mesmos diapositivos: cada um desenha com `c` (caixa, texto, imagem),
   e há um `c` para o jsPDF e outro para o PptxGenJS. Medidas em polegadas, 13,333 × 7,5. */
{
const LIBS={pdf:['https://cdn.jsdelivr.net/npm/jspdf@4.2.1/dist/jspdf.umd.min.js','fontes.js'],pptx:['https://cdn.jsdelivr.net/npm/pptxgenjs@4.0.1/dist/pptxgen.bundle.js']},prontos={};
const script=u=>prontos[u]??=new Promise((ok,no)=>{const s=document.createElement('script');s.src=u;s.onload=ok;s.onerror=()=>{delete prontos[u];s.remove();no(new Error('rede'))};document.head.append(s)});
const INK='#13201f',MUT='#52605f',LIN='#d5dad6',ALT='#eff1ee',BR='#ffffff',NOITE='#0c1f22',COR={V:'#1f7f49',E:'#58697a',D:'#b04f22',A:'#8a8f8c'},GM='#2a6fc9',GS='#d9622b',PC='[por confirmar]';
const LX=.78,LW=13.333-2*LX;
const imagem=(src,w,h)=>new Promise(ok=>{const i=new Image;i.onload=()=>{const k=document.createElement('canvas');k.width=w;k.height=h;const r=Math.min(w/i.width,h/i.height);k.getContext('2d').drawImage(i,(w-i.width*r)/2,(h-i.height*r)/2,i.width*r,i.height*r);ok(k.toDataURL('image/png'))};i.onerror=()=>ok(null);i.src=src});

/* Texto: reduz o tamanho até caber na caixa, para não haver cortes. */
const tela=document.createElement('canvas').getContext('2d');
const linhas=(t,w,f)=>{tela.font=f;let n=0;for(const p of String(t).split('\n')){let l='';n++;for(const x of p.split(' ')){const y=l?l+' '+x:x;if(l&&tela.measureText(y).width>w){n++;l=x}else l=y}}return n};
const cabe=(t,w,h,s,peso,fam,uma)=>{const lh=1.22;for(;s>9;s-=.5){const n=linhas(t,w*72*.97,`${peso} ${s}px ${fam}`);if(n*s*lh<=h*72+1&&(!uma||n===1))break}return s};

function telaPdf(){
 const d=new window.jspdf.jsPDF({orientation:'landscape',unit:'in',format:[7.5,13.333],compress:true});let n=0;
 for(const k in FONTES){d.addFileToVFS(k+'.ttf',FONTES[k]);d.addFont(k+'.ttf',k,'normal')}
 return {slide(f){if(n++)d.addPage([7.5,13.333],'landscape');d.setFillColor(f);d.rect(0,0,13.334,7.5,'F')},
  caixa(x,y,w,h,f){if(w>0&&h>0){d.setFillColor(f);d.rect(x,y,w,h,'F')}},
  linha(P,f,e){d.setDrawColor(f);d.setLineWidth(e/72);d.setLineCap('round');d.setLineJoin('round');d.lines(P.slice(1).map((q,i)=>[q[0]-P[i][0],q[1]-P[i][1]]),P[0][0],P[0][1])},
  bola(x,y,z,f){d.setFillColor(f);d.circle(x,y,z,'F')},
  img(u,x,y,w,h){u&&d.addImage(u,'PNG',x,y,w,h,undefined,'FAST')},
  texto(t,x,y,w,h,o={}){t=String(t??'');if(!t)return;const s=cabe(t,w,h,o.s||14,o.t?600:o.b?700:400,o.t?'Oswald':'"Public Sans"',o.uma),F=o.t?'Oswald':o.b?'PublicB':'Public';
   d.setFont(F,'normal');d.setFontSize(s);d.setTextColor(o.c||INK);const L=d.splitTextToSize(t,w+.01),lh=s*1.22/72,H=L.length*lh,y0=y+(o.v==='m'?(h-H)/2:o.v==='b'?h-H:0);
   L.forEach((l,i)=>d.text(l,o.a==='c'?x+w/2:o.a==='r'?x+w:x,y0+i*lh+s*.98/72,{align:o.a==='c'?'center':o.a==='r'?'right':'left'}))},
  async fim(titulo){d.setProperties({title:titulo});return d.output('blob')}};
}
function telaPpt(){
 const p=new window.PptxGenJS;p.defineLayout({name:'S',width:13.333,height:7.5});p.layout='S';let s;const H=c=>c.slice(1);
 return {slide(f){s=p.addSlide();s.background={color:H(f)}},
  caixa(x,y,w,h,f){if(w>0&&h>0)s.addShape('rect',{x,y,w,h,fill:{color:H(f)},line:{type:'none'}})},
  linha(P,f,e){P.slice(1).forEach((q,i)=>{const o=P[i];s.addShape('line',{x:o[0],y:Math.min(o[1],q[1]),w:q[0]-o[0],h:Math.abs(q[1]-o[1]),flipV:q[1]<o[1],line:{color:H(f),width:e}})})},
  bola(x,y,z,f){s.addShape('ellipse',{x:x-z,y:y-z,w:2*z,h:2*z,fill:{color:H(f)},line:{type:'none'}})},
  img(u,x,y,w,h){u&&s.addImage({data:u,x,y,w,h})},
  texto(t,x,y,w,h,o={}){t=String(t??'');if(!t)return;const z=cabe(t,w,h,o.s||14,o.b||o.t?700:400,'Arial,"Liberation Sans",sans-serif',o.uma);
   s.addText(t,{x,y,w,h,margin:0,fontFace:o.t?'Arial Narrow':'Arial',fontSize:z,bold:!!(o.b||o.t),color:H(o.c||INK),align:{c:'center',r:'right'}[o.a]||'left',valign:{m:'middle',b:'bottom'}[o.v]||'top'})},
  async fim(titulo){p.title=titulo;return p.write({outputType:'blob'})}};
}

/* Um só conjunto de diapositivos para todas as provas, com o mesmo visual da página da equipa. */
function diapositivos(c,{G,D,t,camisas,emb}){
 const E=D.equipas,e=E[t],r=e.reg,a=e.agora||r,C1=e.cor,C2=e.cor2,F=e.f3?G.f3[D.f3]:null,ds=!D.simples,pl=(n,a,b)=>n+' '+(n===1?a:b),fem=D.fem;
 const M=['jan.','fev.','mar.','abr.','mai.','jun.','jul.','ago.','set.','out.','nov.','dez.'],ML=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'],dt=d=>{const[a,m,x]=d.split('-').map(Number);return x+' '+M[m-1]},dc=d=>dt(d).replace('.',''),dl=d=>{const[a,m,x]=d.split('-').map(Number);return `${x} de ${ML[m-1]} de ${a}`},min=m=>m?m+"'":'?';
 const VP={V:3,E:1},TT=k=>E[k]||G.provas.map(p=>p.equipas[k]).find(Boolean)||F?.eq[k]||{curto:k},cor=k=>TT(k).cor||'#0c3f48',gl=x=>x.gm==null?'–':x.gm+'–'+x.gs,sg=n=>n>0?'+'+n:String(n).replace('-','−'),dec=(v,n)=>n?(v/n).toFixed(1).replace('.',','):'–';
 const gp=x=>x.golos?(x.id||x.casa?x.golos:[x.golos[1],x.golos[0]]):null,gc=x=>x.of?(x.casa?x.of:[x.of[1],x.of[0]]):gp(x),porData=R=>R.some(x=>!x.data)?[...R]:[...R].sort((x,y)=>x.data<y.data?-1:x.data>y.data?1:(x.j||0)-(y.j||0));
 if(fem){const o=c.texto.bind(c);c.texto=(x,...a)=>o(typeof x==='string'?noFem(x):x,...a)}
 let np=1;const pag=(tit,sub)=>{np++;c.slide(BR);c.caixa(0,0,.22,7.5,C1);c.caixa(.22,0,.08,7.5,C2);c.texto(tit,LX,.45,LW-1.2,.66,{t:1,s:34,v:'m',uma:1});if(sub)c.texto(sub,LX,1.12,LW-1.2,.32,{s:14,c:MUT,uma:1});c.img(emb[t],13.333-LX-.85,.42,.85,.85);c.texto(np,12.95,7.1,.25,.25,{s:10,c:MUT,a:'r',uma:1})};
 const vd=(x,y,l,s=.28,b)=>{if(b)c.caixa(x-.02,y-.02,s+.04,s+.04,BR);c.caixa(x,y,s,s,COR[l]);c.texto(l==='A'?'*':l,x,y,s,s,{b:1,s:s*40,c:BR,a:'c',v:'m',uma:1})},vds=(f,x,y,s,b)=>f.forEach((l,i)=>vd(x+i*(s+.07),y,l,s,b));
 const barra=(tit,x,y,w)=>c.texto(tit,x,y,w,.36,{t:1,s:19,v:'m',uma:1});
 const lista=(L,x,y,w,h,f,max=.44,ln=LIN)=>{const a=Math.min(max,h/Math.max(1,L.length));L.forEach((v,i)=>{f(v,x,y+i*a,w,a,i);if(ln)c.caixa(x,y+i*a+a-.008,w,.008,ln)});return y+L.length*a};
 const mosaico=(k,x,y,s)=>{c.caixa(x,y,s,s,BR);const p=s*.09;c.img(emb[k],x+p,y+p,s-2*p,s-2*p)};
 const placar=(k1,k2,meio,y,h)=>{const W=2.3,L=(13.333-W)/2,m=Math.min(1.3,h*.64);[[k1,0],[k2,L+W]].forEach(([k,x],i)=>{c.caixa(x,y,L,h,cor(k));const X=i?x+.35:x+L-.35-m;mosaico(k,X,y+(h-m)/2,m);c.texto(TT(k).curto,i?X+m+.25:.4,y+.1,L-m-.95,h-.2,{t:1,s:36,c:BR,v:'m',a:i?'l':'r'})});c.texto(meio,L,y,W,h,{t:1,s:60,a:'c',v:'m',uma:1})};

 /* Próximo jogo: o da prova ou, se já houver, o da fase seguinte. */
 let n=e.proximos[0],dep=e.proximos.slice(1,3);
 if(F){const L=e.f3.jogos.filter(g=>!g.golos&&(!g.data||g.data>=F.atualizado)).map(g=>({...g,casa:g.casa===t,adv:g.casa===t?g.fora:g.casa})).sort((x,y)=>(x.data||'9')<(y.data||'9')?-1:1);n=L[0];dep=L.slice(1,3)}
 const depois=dep.length?'Depois: '+dep.map(x=>`${TT(x.adv).curto} (${x.casa?'casa':'fora'}${x.data?', '+dc(x.data):''})`).join(' e ')+'.':'',lugar=k=>{const q=E[k];if(!q)return '';const z=q.agora||q.reg;return [q.pos&&q.pos+'.º lugar',z.pts!=null&&pl(z.pts,'ponto','pontos')].filter(Boolean).join(', ')};

 /* 1. Capa */
 c.slide(C1);c.caixa(8.7,0,.18,7.5,C2);c.caixa(8.88,0,4.46,7.5,BR);c.img(emb[t],9.61,2.25,3,3);
 c.texto(`${D.prova}. ${D.assoc||G.assoc}, ${G.epoca}`,LX,.7,7.5,.35,{s:16,c:BR,uma:1});c.texto(e.curto,LX,1.4,7.5,2.45,{t:1,s:80,c:BR,v:'m'});c.texto(e.nome,LX,3.95,7.5,.4,{s:18,c:BR,uma:1});
 const nums=[[e.pos?e.pos+'.º':'–',e.pos?'lugar':'lugar por confirmar'],...(r.j==null?[[e.conhecidos,e.conhecidos===1?'resultado conhecido':'resultados conhecidos']]:[[a.pts,`pontos em ${pl(a.j,'jogo','jogos')}`],[a.gm!=null?gl(a):gl(r),'golos'+(a.gm==null&&r.gm!=null?` em ${r.j} jogos`:'')]])];
 nums.forEach(([x,b],i)=>{const X=LX+i*1.85;c.texto(x,X,4.85,1.75,.9,{t:1,s:46,c:BR,v:'b',uma:1});c.texto(b,X,5.8,1.65,.35,{s:14,c:BR,uma:1})});
 if(e.forma.length){vds(e.forma,LX+5.65,5.25,.3,1);c.texto(e.forma.length===5?'últimos cinco':'últimos '+e.forma.length,LX+5.65,5.8,1.8,.35,{s:14,c:BR,uma:1})}
 c.texto((D.nac||ds?'Dados atualizados a ':'Pesquisa de ')+dl(D.atualizado||G.atualizado)+(ds||D.nac||e.plantel?'.':'. Sem nomes de jogadores.'),LX,6.75,7.5,.3,{s:12,c:BR,uma:1});

 /* 2. Resumo */
 {pag('Resumo',`${D.prova}, ${G.epoca}`);const X=LX,w=4.1;c.caixa(X,1.75,w,4.35,C1);c.caixa(X,1.75,.14,4.35,C2);c.texto('Próximo jogo',X+.4,1.93,w-.6,.35,{b:1,s:15,c:BR,v:'m'});
 if(n){mosaico(n.adv,X+.4,2.42,1.05);c.texto(TT(n.adv).curto,X+1.62,2.42,w-1.8,.68,{t:1,s:26,c:BR,v:'b'});c.texto(lugar(n.adv),X+1.62,3.13,w-1.8,.34,{s:13,c:BR,uma:1});c.texto((n.data?dl(n.data):'Data por confirmar')+(n.hora?', '+n.hora:''),X+.4,3.68,w-.6,.35,{b:1,s:16,c:BR,uma:1});c.texto(`${n.casa?'Em casa':'Fora'}${n.j?`, ${n.j}.ª jornada`:''}${F?` da ${F.nome}`:''}\n${n.campo||'Campo por confirmar'}${n.hora?'':'\nHora por confirmar'}`,X+.4,4.06,w-.6,1.05,{s:14,c:BR});c.caixa(X+.4,5.2,w-.7,.01,BR);c.texto(depois||'Jogos seguintes por confirmar.',X+.4,5.3,w-.7,.65,{s:13,c:BR})}else c.texto(D.seguinte||'Por confirmar.',X+.4,2.5,w-.7,1.4,{s:16,c:BR});
 [['Pontos fortes',e.fortes.length?e.fortes:['Os números ainda não mostram um ponto forte claro.']],['A vigiar',e.vigiar.length?e.vigiar:['Sem alertas nos números.']]].forEach(([k,L],i)=>{const Y=LX+w+.45+i*3.72,v=3.45;barra(k,Y,1.72,v);c.caixa(Y,2.15,v,.03,C1);lista(L,Y,2.2,v,3.9,(z,x,y,W,h)=>c.texto(z,x,y+.04,W,h-.08,{s:14,v:'m'}),.7)});
 if(e.distancia)c.texto(e.distancia,LX,6.28,LW,.32,{b:1,s:15,uma:1});if(e.nota)c.texto(e.nota,LX,e.distancia?6.62:6.3,LW-.6,.62,{s:12,c:MUT})}

 /* 3. Classificação */
 {const N=D.ordem.length,h=Math.min(.42,4.72/N),s=Math.min(14,h*39),lz=i=>ds?i+1===D.apuram:(D.linhas||[D.apuram]).includes(i+1),K=[['J',6.15,.5,q=>q.j],['V',6.7,.5,q=>q.v],['E',7.25,.5,q=>q.e],['D',7.8,.5,q=>q.d],['Golos',8.4,.95,q=>gl(q)],['DG',9.4,.6,q=>q.gm==null?'–':sg(q.gm-q.gs)],['Pts',10.05,.65,q=>q.pts]];
 pag('Classificação',D.inc?`${D.prova}: o que se conhece da tabela`:`${D.prova}, após ${D.jornada} jornadas`);K.forEach(([k,x,w])=>c.texto(k,x,1.55,w,.28,{s:12,c:MUT,a:'r',v:'m'}));c.texto('Últimos cinco',10.85,1.55,1.7,.28,{s:12,c:MUT,a:'r',v:'m'});c.caixa(LX-.1,1.86,LW+.2,.02,INK);
 D.ordem.forEach((k,i)=>{const q=E[k],Y=1.89+i*h,S=k===t,co=S?BR:INK,z=Math.min(.24,h-.08);if(S)c.caixa(LX-.1,Y,LW+.2,h,C1);c.texto(D.inc?q.pos??'–':i+1,LX,Y,.4,h,{s,c:S?BR:MUT,v:'m',b:S});if(S)c.caixa(LX+.48,Y+.02,h-.04,h-.04,BR);c.img(emb[k],LX+.5,Y+.04,h-.08,h-.08);c.texto(q.curto+(q.reg.adm?' *':''),LX+1.05,Y,4.2,h,{s,c:co,v:'m',b:1,uma:1});K.forEach(([H,x,w,f])=>c.texto(f(q.reg)??'–',x,Y,w,h,{s:H==='Pts'?s+1:s,c:co,v:'m',a:'r',b:S||H==='Pts',uma:1}));if(q.forma.length)vds(q.forma,12.55-q.forma.length*(z+.07)+.07,Y+(h-z)/2,z,S);c.caixa(LX-.1,Y+h-.008,LW+.2,lz(i)?.03:.008,lz(i)?INK:LIN)});
 const ad=D.ordem.filter(k=>E[k].reg.adm);c.texto(`${D.zona||''}${ad.length?` * ${ad.map(k=>E[k].curto).join(', ')}: ${D.adm}`:''}${D.golos_nota?' '+D.golos_nota:''}`,LX,6.7,LW-.5,.6,{s:12,c:MUT})}

 /* 4. Percurso: pontos ao longo da época, casa e fora */
 {const R=porData(e.res.filter(x=>x.r)),N=R.length;let ac=0;const S=R.map(x=>ac+=VP[x.r]||0),ok=N>2&&ac===a.pts&&N===a.j,cj=q=>{const L=R.filter(x=>x.casa===q&&x.golos&&x.r!=='A');return{n:L.length,p:L.reduce((s,x)=>s+(VP[x.r]||0),0),m:L.reduce((s,x)=>s+gc(x)[0],0),s:L.reduce((s,x)=>s+gc(x)[1],0)}},A=cj(true),B=cj(false),cmp=A.n&&B.n&&A.n+B.n===N&&N===a.j;
 const kn=e.res.filter(x=>x.golos&&x.r!=='A'),td=a.j&&kn.length===a.j,fx=r.j==null?[]:[[`${a.v??r.v}-${a.e??r.e}-${a.d??r.d}`,'vitórias, empates, derrotas'],...(e.ratq&&e.rdef?[[e.ratq+'.º',/Série/.test(D.prova)&&!ds?'ataque da série':'ataque da prova'],[e.rdef+'.ª',/Série/.test(D.prova)&&!ds?'defesa da série':'defesa da prova']]:[[dec(a.pts,a.j),'pontos por jogo']]),...(td?[[kn.filter(x=>!gc(x)[1]).length,'jogos sem sofrer golos'],[kn.filter(x=>!gc(x)[0]).length,'jogos sem marcar']]:[])];
 if(ok||cmp||fx.length){pag('Percurso na época',e.agora?`${pl(a.pts,'ponto','pontos')} em ${pl(a.j,'jogo','jogos')}, já com jogos posteriores à ${D.jornada}.ª jornada`:`${pl(r.pts??0,'ponto','pontos')} em ${pl(r.j??0,'jogo','jogos')}`);const W=cmp?7.1:LW,p=W/N;
 if(ok){barra('Pontos ao longo da época',LX,1.6,W);const b=4.45,H=2.05,m=Math.max(ac,1),P=S.map((v,i)=>[LX+p*(i+.5),b-H*v/m]),z=Math.min(.27,p-.05);c.caixa(LX,b,W,.012,MUT);c.linha(P,C1,3);P.forEach(q=>c.bola(q[0],q[1],.055,C1));c.texto(ac,P[N-1][0]-.6,P[N-1][1]-.42,.75,.34,{t:1,s:20,a:'r',v:'b',uma:1});R.forEach((x,i)=>{const X=LX+p*(i+.5);vd(X-z/2,b+.1,x.r,z);c.texto(x.j||i+1,X-p/2,b+.1+z+.03,p,.22,{s:10,c:MUT,a:'c',uma:1})});c.texto('Por ordem de data; em baixo, o número da jornada.',LX,b+.68,W,.24,{s:11,c:MUT,uma:1})}
 else{barra('Pontos ao longo da época',LX,1.6,W);c.texto('Faltam resultados para desenhar a evolução dos pontos.',LX,2.1,W,.4,{s:14,c:MUT})}
 if(cmp){const X=LX+W+.55,w=LW-W-.55;barra('Casa e fora, por jogo',X,1.6,w);[['Pontos','p'],['Golos marcados','m'],['Golos sofridos','s']].forEach(([k,f],i)=>{const Y=2.1+i*1;c.texto(k,X,Y,w,.27,{b:1,s:13,v:'m'});const u=A[f]/A.n,v=B[f]/B.n,mx=Math.max(u,v,.01);[['Casa',u,C1,dec(A[f],A.n)],['Fora',v,MUT,dec(B[f],B.n)]].forEach(([q,g,co,tx],j)=>{const y=Y+.3+j*.27;c.texto(q,X,y,.55,.24,{s:12,v:'m'});c.caixa(X+.58,y+.05,Math.max(.02,(w-1.15)*g/mx),.14,co);c.texto(tx,X+w-.5,y-.02,.5,.28,{t:1,s:14,a:'r',v:'m'})})});c.texto(`${A.p} pontos em ${pl(A.n,'jogo','jogos')} em casa, ${B.p} em ${pl(B.n,'jogo','jogos')} fora.`,X,5.13,w,.24,{s:11,c:MUT,uma:1})}
 fx.forEach(([x,b],i)=>{const w=LW/fx.length;c.caixa(LX+i*w,5.72,w-.25,.03,C1);c.texto(x,LX+i*w,5.8,w-.25,.65,{t:1,s:32,v:'m',uma:1});c.texto(b,LX+i*w,6.47,w-.25,.3,{s:12,c:MUT,uma:1})})}}

 /* 5. Golos por período (só com fichas) */
 if(ds){pag('Quando marca e quando sofre',`Golos por período do jogo, em ${pl(e.fichas,'ficha','fichas')} do campeonato`);
 const P=['1–15','16–30','31–45','46–60','61–75','76–90'],mx=Math.max(1,...e.gm,...e.gs),W=7.7,b=4.95,H=2.45;c.caixa(LX,1.72,.16,.16,GM);c.texto('Marcados',LX+.24,1.63,1.1,.34,{s:13,v:'m'});c.caixa(LX+1.45,1.72,.16,.16,GS);c.texto('Sofridos',LX+1.69,1.63,1.1,.34,{s:13,v:'m'});
 P.forEach((p,i)=>{const x=LX+i*W/6;[[e.gm[i],GM,.18],[e.gs[i],GS,.64]].forEach(([v,co,o])=>{const h=H*v/mx;c.caixa(x+o,b-h,.42,h,co);c.texto(v,x+o,b-h-.3,.42,.28,{b:1,s:14,a:'c',v:'b'})});c.texto(p,x,b+.07,1.24,.3,{s:12,c:MUT,a:'c'})});c.caixa(LX,b,W,.012,MUT);
 const pico=a=>{const m=Math.max(...a);return m?[a.map((v,i)=>v===m?P[i]:0).filter(Boolean).join(', ').replace(/, ([^,]*)$/,' e $1'),pl(m,'golo','golos')+(a.filter(v=>v===m).length>1?' em cada período':'')]:['–','sem golos']};
 [['Quando marca mais',pico(e.gm),1.65,GM],['Quando sofre mais',pico(e.gs),3.5,GS]].forEach(([k,[a,q],y,co])=>{const x=LX+8.15,w=LW-8.15;c.caixa(x,y,w,1.65,ALT);c.caixa(x,y,.09,1.65,co);c.texto(k,x+.28,y+.13,w-.45,.3,{b:1,s:13});c.texto(a,x+.28,y+.45,w-.45,.72,{t:1,s:28,v:'m',uma:1});c.texto(q,x+.28,y+1.22,w-.45,.3,{s:13,c:MUT})});
 const o=x=>[x.n?`${x.v}-${x.e}-${x.d}`:'–',x.n?`vitórias, empates e derrotas em ${pl(x.n,'jogo','jogos')}`:'ainda não aconteceu'],v=LW/3;[['Quando marca primeiro',o(e.primeiro)],['Quando sofre primeiro',o(e.sofre1)],['Contra o top 4 atual',e.top4.j?[pl(e.top4.pts,'ponto','pontos'),`em ${pl(e.top4.j,'jogo','jogos')}: ${e.top4.v}-${e.top4.e}-${e.top4.d}, golos ${e.top4.gm}–${e.top4.gs}`]:['–','ainda não jogou com nenhuma']]].forEach(([k,x],i)=>{const X=LX+i*v;c.caixa(X,5.52,v-.3,.03,C1);c.texto(k,X,5.6,v-.3,.3,{b:1,s:13,v:'m'});c.texto(x[0],X,5.88,v-.3,.5,{t:1,s:24,v:'m',uma:1});c.texto(x[1],X,6.4,v-.3,.28,{s:12,c:MUT,uma:1})});
 if(e.sem_minuto||e.sem_ficha)c.texto(`${e.sem_minuto?`${pl(e.sem_minuto,'golo sem minuto conhecido não entra','golos sem minuto conhecido não entram')} no gráfico. `:''}${e.sem_ficha?`Falta a ficha de ${pl(e.sem_ficha,'jogo','jogos')}.`:''}`,LX,6.85,LW-.6,.28,{s:12,c:MUT,uma:1})}

 /* 6. Resultados: do mais recente para o mais antigo, golos da equipa primeiro */
 {const R=porData(e.res).reverse(),h=Math.ceil(R.length/2),w=(LW-.6)/2;pag('Resultados jogo a jogo','Do mais recente para o mais antigo, com os golos da equipa primeiro'+(e.res.every(x=>x.golos||x.r==='A')?'':`. Conhecem-se ${e.res.filter(x=>x.golos).length} de ${e.res.length} marcadores`));
 [R.slice(0,h),R.slice(h)].forEach((L,i)=>lista(L,LX+i*(w+.6),1.65,w,5.05,(x,X,Y,W,A)=>{const s=Math.min(15,A*36),z=Math.min(.3,A-.08),m=Math.min(.38,A-.08);if(x.r)vd(X,Y+(A-z)/2,x.r,z);c.img(emb[x.adv],X+.45,Y+(A-m)/2,m,m);c.texto(E[x.adv].curto,X+.98,Y,W-3.35,A,{s,b:1,v:'m',uma:1});c.texto(`${x.j?'J'+x.j+', ':''}${x.casa?'casa':'fora'}${x.data?', '+dc(x.data):''}`,X+W-2.3,Y,1.35,A,{s:Math.min(12,s),c:MUT,v:'m',uma:1});c.texto(x.golos?gp(x).join('–')+(x.of?' *':''):x.r?'–':'por conf.',X+W-.9,Y,.9,A,{t:1,s:x.golos||x.r?Math.min(20,A*46):12,v:'m',a:'r',uma:1})},.6));
 const of=e.res.filter(x=>x.of),N=[e.res.some(x=>x.r==='A')&&'* Derrota administrativa.',of.length&&'* Na tabela conta '+of.map(x=>`${(x.casa?x.of:[x.of[1],x.of[0]]).join('–')} com ${E[x.adv].curto}`).join(' e ')+'.',!ds&&!D.nac&&e.res.some(x=>x.r&&!x.golos)&&'Um traço marca um jogo com desfecho conhecido e marcador por confirmar.'].filter(Boolean).join(' ');if(N)c.texto(N,LX,6.8,LW-.6,.3,{s:12,c:MUT,uma:1})}

 /* 7. Último jogo (só com fichas) */
 if(ds){const x=[...e.res].reverse().find(x=>x.r!=='A'),g=x&&D.jogos[x.id];if(g){np++;c.slide(BR);placar(g.casa,g.fora,g.golos?g.golos.join('–'):'–',0,1.65);c.caixa(0,1.7,13.333,.45,NOITE);c.texto(`Último jogo. ${g.j}.ª jornada, ${dl(g.data)}. ${g.campo}. Árbitro: ${g.arbitro||PC}`,LX,1.7,LW,.45,{s:14,c:BR,v:'m',uma:1});c.texto(np,12.95,7.1,.25,.25,{s:10,c:MUT,a:'r',uma:1});
 const w=3.85,m=g.marcadores,mn=v=>{const[a,b]=String(v||'').split('+').map(Number);return a?a+(b||0)/100:0},ord=m.every((v,i)=>v.min&&(!i||mn(v.min)>=mn(m[i-1].min)));let p=0,q=0;barra('Golos',LX,2.35,w);
 m.length?lista(m,LX,2.8,w,g.vermelhos.length?2.75:3.9,(v,X,Y,W,h)=>{v.eq===g.casa?p++:q++;const s=Math.min(14,h*38),z=Math.min(.32,h-.06);c.texto(ord?`${p}–${q}`:'',X,Y,.6,h,{t:1,s:s+3,v:'m',uma:1});c.texto(min(v.min),X+.62,Y,.62,h,{s:s-1,c:MUT,v:'m',uma:1});c.texto((v.nome||(v.tipo==='ag'?'Autogolo':PC))+(v.tipo==='gp'?' (penálti)':v.tipo==='ag'&&v.nome?' (autogolo)':''),X+1.25,Y,W-1.7,h,{s,b:1,v:'m',uma:1});c.img(emb[v.eq],X+W-z,Y+(h-z)/2,z,z)},.44):c.texto(g.golos&&!g.sem_ficha?'Sem golos.':PC,LX,2.8,w,.4);
 if(g.vermelhos.length){barra('Expulsões',LX,5.7,w);c.texto(g.vermelhos.map(v=>`${v.nome} (${E[v.eq].curto}), ${min(v.min)}`).join('\n'),LX,6.1,w,.8,{s:13})}
 [g.casa,g.fora].forEach((k,i)=>{const X=LX+w+.4+i*3.8,W=3.62,o=g.onzes?.[k],gg=n=>m.filter(v=>v.nome===n&&v.eq===k&&v.tipo!=='ag').length;c.caixa(X,2.35,W,4.5,ALT);c.caixa(X,2.35,W,.09,cor(k));c.texto(E[k].curto,X+.2,2.5,W-.4,.34,{t:1,s:17,v:'m',uma:1});c.texto('Treinador: '+(g.treinadores?.[i]||PC),X+.2,2.83,W-.4,.24,{s:11,c:MUT,uma:1});
 if(o){lista(o.titulares,X+.2,3.12,W-.4,2.95,(n,x,Y,Q,h,j)=>{c.texto(n,x,Y,Q-1.1,h,{s:12.5,v:'m',uma:1});c.texto([!j&&'guarda-redes',gg(n)&&pl(gg(n),'golo','golos')].filter(Boolean).join(', '),x+Q-1.1,Y,1.1,h,{s:10.5,c:MUT,v:'m',a:'r',uma:1})},.27);c.texto('Entraram: '+(o.suplentes.map(n=>n+(gg(n)?` (${pl(gg(n),'golo','golos')})`:'')).join(', ')||'ninguém')+'.',X+.2,6.15,W-.4,.62,{s:11.5,c:MUT})}else c.texto('Onze: '+PC,X+.2,3.2,W-.4,.4,{s:14})});
 c.texto(g.nota||'Onzes pela ordem da ficha, que não indica o sistema tático.',LX,6.95,LW-.6,.28,{s:11,c:MUT,uma:1})}}

 /* Nome que não cabe em letra legível: primeiro e último, ou só a inicial e o último. */
 const nomeQ=(x,w,h)=>{const f=y=>cabe(y,w,h,13,400,'"Public Sans",Arial,sans-serif',1)>=10.5,p=x.split(' '),u=p[p.length-1];return f(x)||p.length<2?x:p.length>2&&f(p[0]+' '+u)?p[0]+' '+u:p[0][0]+'. '+u};
 /* 8. Plantel em cartões por setor */
 if(e.plantel){const m=!ds&&e.plantel.some(x=>x.j!=null),J=x=>x.tit+x.sup?x.tit+(x.sup?'+'+x.sup:''):'–',om=e.omitidos?` Mais ${e.omitidos} sem nome: menores ou idade por confirmar.`:'';
 pag('Plantel',!e.plantel.length?'':ds?`Jogos a titular + como suplente utilizado, em ${pl(e.fichas,'ficha','fichas')} do campeonato.${e.pos_fonte?' Posições segundo o '+e.pos_fonte+'.':''}${e.tem_setores?'':' Só os guarda-redes estão confirmados.'}`:m?`Jogadores utilizados na ${fem?D.prova:'Liga 3'}, com jogos e minutos. Dados de ${dl(D.data_jog)}.${om}`:(e.parcial?'Lista parcial: faltam jogadores.':'Pode haver entradas e saídas mais recentes.')+om);
 const sp=e.plantel.filter(x=>!x.setor),g=k=>e.plantel.filter(x=>x.setor===k),n3=Math.ceil(sp.length/3),C=ds&&!e.tem_setores?[['Guarda-redes',g('GR')],['Jogadores de campo',sp.slice(0,n3)],['',sp.slice(n3,2*n3)],['',sp.slice(2*n3)]]:[['Guarda-redes',g('GR')],['Defesas',g('DEF')],['Médios',g('MED')],['Avançados',g('AVA')]],nota=sp.length&&!(ds&&!e.tem_setores),Hm=nota?4.75:5.15,w=(LW-.6)/4,mx=Math.max(...C.map(x=>x[1].length),1),hl=Math.min(.42,(Hm-.75)/mx),H=.75+hl*mx;
 if(!e.plantel.length)c.texto('Plantel por confirmar.',LX,1.7,LW,.4,{s:18});else C.forEach(([k,L],i)=>{const X=LX+i*(w+.2);c.caixa(X,1.6,w,H,ALT);c.texto(k,X+.18,1.68,w-.8,.4,{t:1,s:18,v:'m',uma:1});if(k)c.texto(ds&&!e.tem_setores&&i?sp.length:L.length||'',X+w-.7,1.68,.52,.4,{s:13,c:MUT,a:'r',v:'m'});c.caixa(X+.18,2.1,w-.36,.035,C1);if(!L.length)return c.texto('Por confirmar',X+.18,2.2,w-.36,.35,{s:13,c:MUT});
 lista(L,X+.18,2.2,w-.36,H-.65,(x,x0,Y,W,h)=>{const s=Math.min(13.5,h*40),off=ds&&!(x.tit+x.sup),d=ds?J(x)+(x.golos?`, ${x.golos} g`:''):m?`${x.j} j, ${x.min}'`:x.g?pl(x.g,'golo','golos'):'',z=d?(m||x.golos?.88:.62):0,q=x.num!=null?.4:0;if(q){c.caixa(x0,Y+h*.13,.32,h*.72,C1);c.texto(x.num,x0,Y+h*.13,.32,h*.72,{b:1,s:Math.min(11,s),c:BR,a:'c',v:'m',uma:1})}c.texto(nomeQ(x.nome,W-q-z,h),x0+q,Y,W-q-z,h,{s,v:'m',uma:1,c:off?MUT:INK});if(d)c.texto(d,x0+W-z,Y,z,h,{s:Math.min(11,s),v:'m',a:'r',c:MUT,uma:1})},hl)});
 if(nota)c.texto((ds?'Também utilizados, posição por confirmar: ':'Posição por confirmar: ')+sp.map(x=>x.nome+(ds?` (${J(x)})`:'')).join(', ')+'.',LX,6.45,LW-.6,.65,{s:12,c:MUT})}

 /* 9. Marcadores */
 const golo=mx=>([n,q,p],x,y,W,h)=>{c.texto(n+(p?` (${p} gp)`:''),x,y,W*.56,h,{s:14,b:1,v:'m',uma:1});c.caixa(x+W*.59,y+h*.32,W*.29*q/mx,h*.36,C1);c.texto(q,x+W-.45,y,.45,h,{t:1,s:18,v:'m',a:'r'})};
 if(ds){pag('Jogadores a seguir');const w=(LW-.8)/3,m=e.marcadores.slice(0,10),u=[...e.plantel].filter(x=>x.tit+x.sup).sort((a,b)=>b.tit-a.tit||b.sup-a.sup).slice(0,10),X=LX+w+.4,Z=X+w+.4,cb=(k,x)=>{barra(k,x,1.5,w);c.caixa(x,1.9,w,.035,C1)};
 cb('Marcadores',LX);m.length?lista(m,LX,1.98,w,4.7,golo(m[0][1]),.47):c.texto('Sem golos.',LX,2.05,w,.4);
 cb('Mais utilizados',X);lista(u,X,1.98,w,4.7,(v,x,y,W,h)=>{c.texto(v.nome,x,y,W-1.3,h,{s:14,b:1,v:'m',uma:1});c.texto(`${v.tit} a titular${v.sup?' + '+v.sup:''}`,x+W-1.3,y,1.3,h,{s:12,v:'m',a:'r',c:MUT,uma:1})},.47);
 cb('Expulsões',Z);e.vermelhos.length?lista(e.vermelhos,Z,1.98,w,4.7,(v,x,y,W,h)=>{c.texto(v.nome,x,y,W-1.2,h,{s:14,b:1,v:'m',uma:1});c.texto(`${min(v.min)}, J${v.j}`,x+W-1.2,y,1.2,h,{s:12,v:'m',a:'r',c:MUT,uma:1})},.47):c.texto('Nenhuma nas fichas.',Z,2.05,w,.4);
 c.texto('gp: golos de penálti. J: jornada. Amarelos: as fichas usadas não os trazem.',LX,6.85,LW-.6,.28,{s:12,c:MUT,uma:1})}
 else if(e.plantel&&e.marcadores?.length){const m=e.marcadores,h=Math.ceil(m.length/2),q=(LW-.6)/2;pag('Marcadores',`${pl(m.reduce((s,x)=>s+x[1],0),'golo','golos')} com autor conhecido, em ${r.gm} da equipa${D.nac?'':' na primeira fase'}.${D.data_jog?` Dados de ${dl(D.data_jog)}.`:''}`);[m.slice(0,h),m.slice(h)].forEach((L,i)=>L.length&&lista(L,LX+i*(q+.6),1.7,q,5,golo(m[0][1]),.5))}

 /* 10. Equipa técnica */
 {const T=e.tecnica,tp=T.some(x=>/^Treinadora?$/.test(x.funcao)),L=ds&&e.treinador&&!tp?[{nome:e.treinador,funcao:'Treinador'},...T]:T;if(L.length){pag('Equipa técnica',ds||tp?'Época '+G.epoca:'Treinador principal por confirmar');const w=(LW-.5)/3,k=Math.ceil(L.length/3),h=Math.min(1.3,(5.2-.22*(k-1))/k);L.forEach((x,i)=>{const X=LX+(i%3)*(w+.25),Y=1.7+Math.floor(i/3)*(h+.22),S=/^Treinadora?$/.test(x.funcao);c.caixa(X,Y,w,h,S?C1:ALT);c.caixa(X,Y,.09,h,S?C2:C1);c.texto(x.nome,X+.3,Y+.08,w-.5,h/2-.06,{b:1,s:18,v:'b',uma:1,c:S?BR:INK});c.texto(x.funcao==='Equipa técnica'?'Função por confirmar':x.funcao,X+.3,Y+h/2+.05,w-.5,h/2-.12,{s:13,c:S?BR:MUT})})}}

 /* 11. Equipamentos */
 if(e.equipamentos){pag('Equipamentos','Marca: '+(e.marca||PC));const q=e.equipamentos.slice(0,4),w=(LW-.6)/4;q.forEach((k,i)=>{const x=LX+i*(w+.2);c.caixa(x,1.6,w,4.65,ALT);c.img(camisas[i],x+(w-2.1)/2,1.75,2.1,3.04);c.texto(k.tipo,x+.2,4.95,w-.4,.32,{b:1,s:15,uma:1});c.texto(k.desc,x+.2,5.28,w-.4,.85,{s:12.5})});c.texto((e.equip_nota||'')+' Ilustrações só das cores; a tracejado, o que falta confirmar.',LX,6.4,LW-.6,.66,{s:12,c:MUT})}

 /* 12. Taça */
 if(e.taca){pag(e.taca.titulo);lista(e.taca.jogos,LX,1.7,LW,4.3,([d,a,g,x],X,Y,W,h)=>{vd(X,Y+(h-.3)/2,x,.3);c.texto(d,X+.5,Y,1.5,h,{s:14,c:MUT,v:'m',uma:1});c.texto(a,X+2.1,Y,W-4.2,h,{b:1,s:17,v:'m',uma:1});c.texto(g,X+W-2,Y,2,h,{t:1,s:22,v:'m',a:'r',uma:1})},.7);c.texto(e.taca.seguinte,LX,6.2,LW-.6,.8,{s:15})}

 /* 13. Fase seguinte */
 if(F){const f=e.f3,ca=f.fase==='campeao',P=F[ca?'campeao':'manutencao'],z=f.reg,J=[...f.jogos.filter(g=>g.golos).slice(-3),...f.jogos.filter(g=>!g.golos&&!(g.data<F.atualizado)).slice(0,7)].slice(0,8),tit=ca?F.tc||'apuramento de campeão':F.tm||'manutenção e descida';
 pag(`${F.nome}: ${fem?tit:tit[0].toLowerCase()+tit.slice(1)}${f.serie?', '+f.serie:''}`,z?`${z.pos}.º lugar, ${pl(z.pts,'ponto','pontos')} em ${pl(z.j,'jogo','jogos')}. Golos ${gl(z)}`:'');if(!z)c.texto(P.texto,LX,1.2,LW-1.2,.85,{s:13,c:MUT});
 const w=5.3;if(f.adv.length){barra('Adversários',LX,2.2,w);c.caixa(LX,2.6,w,.035,C1);const k2=Math.ceil(f.adv.length/2),h=Math.min(.62,4.3/k2);f.adv.forEach((k,i)=>{const X=LX+Math.floor(i/k2)*w/2,Y=2.7+i%k2*h,s=Math.min(.46,h-.08);c.img(emb[k],X,Y+(h-s)/2,s,s);c.texto(TT(k).curto,X+.6,Y,w/2-.7,h,{s:15,b:1,v:'m',uma:1})})}
 const X=LX+(f.adv.length?w+.5:0),W=LW-(f.adv.length?w+.5:0);if(J.length){barra(J.some(g=>g.golos)?'Jogos':'Próximos jogos',X,2.2,W);c.caixa(X,2.6,W,.035,C1);lista(J,X,2.66,W,4.3,(g,x,Y,Q,h)=>{const s=Math.min(.36,h-.08),m=x+.95+(Q-.95)/2;c.texto(g.data?dc(g.data):g.j?'J'+g.j:'',x,Y,.9,h,{s:12,c:MUT,v:'m',uma:1});c.texto(TT(g.casa).curto,x+.9,Y,m-x-1.85,h,{s:13.5,b:1,a:'r',v:'m',uma:1});c.img(emb[g.casa],m-.85,Y+(h-s)/2,s,s);c.texto(g.golos?g.golos.join('–'):g.hora||'vs',m-.45,Y,.9,h,{t:g.golos||g.hora?1:0,s:g.golos||g.hora?17:13,c:g.golos||g.hora?INK:MUT,a:'c',v:'m',uma:1});c.img(emb[g.fora],m+.5,Y+(h-s)/2,s,s);c.texto(TT(g.fora).curto,m+.95,Y,x+Q-m-.95,h,{s:13.5,b:1,v:'m',uma:1})},.56)}}

 /* 14. Próximo jogo */
 if(n){const[k1,k2]=n.casa?[t,n.adv]:[n.adv,t];np++;c.slide(BR);placar(k1,k2,n.hora||'vs',0,3);c.caixa(0,3.05,13.333,.7,NOITE);c.texto(`Próximo jogo. ${n.j?n.j+'.ª jornada'+(F?` da ${F.nome}`:'')+', ':''}${n.data?dl(n.data):'data por confirmar'}${n.hora?'':', hora por confirmar'}`,LX,3.05,LW,.7,{b:1,s:18,c:BR,a:'c',v:'m',uma:1});
 [k1,k2].forEach((k,i)=>{const q=E[k],X=LX+i*(LW/2+.15),W=LW/2-.15;c.caixa(X,4.15,W,1.75,ALT);c.caixa(X,4.15,W,.08,cor(k));c.texto(TT(k).curto,X+.25,4.32,W-.5,.4,{t:1,s:20,v:'m',uma:1});if(q){const z=q.agora||q.reg;c.texto([lugar(k),z.gm!=null&&`golos ${gl(z)}`].filter(Boolean).join(', ')+(F?' na primeira fase':''),X+.25,4.75,W-.5,.35,{s:15,uma:1});if(q.forma.length){vds(q.forma,X+.25,5.28,.3);c.texto('últimos cinco',X+.35+q.forma.length*.37,5.28,2,.3,{s:12,c:MUT,v:'m'})}}else c.texto('Jogou a primeira fase noutra série.',X+.25,4.75,W-.5,.35,{s:15,c:MUT,uma:1})});
 c.texto([n.campo||'Campo por confirmar.',depois].filter(Boolean).join('\n'),LX,6.15,LW,.8,{s:15,a:'c'})}
}

/* camisa(k,i) devolve o SVG da página; aqui passa a imagem com cores fixas. */
window.exportarScouting=async({G,D,t,tipo,camisa,src=k=>`emblemas/${k}.png`})=>{
 await Promise.all([...LIBS[tipo].map(script),...(document.fonts?['600 20px Oswald','400 16px "Public Sans"','700 16px "Public Sans"'].map(f=>document.fonts.load(f).catch(()=>0)):[])]);
 const emb={},E=D.equipas;
 const f3=E[t].f3,KS=new Set([...D.ordem,...(f3?[...f3.adv,...f3.jogos.flatMap(g=>[g.casa,g.fora])]:[])]);await Promise.all([...KS].map(async k=>{emb[k]=await imagem(src(k),k===t?460:220,k===t?460:220)}));
 const camisas=await Promise.all((E[t].equipamentos||[]).slice(0,4).map((k,i)=>{const s=camisa(k,'x'+i).replace(/var\(--mut\)/g,MUT).replace(/viewBox="0 0 200 \d+"/,'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 290" width="600" height="870"');return imagem('data:image/svg+xml;charset=utf-8,'+encodeURIComponent(s),600,870)}));
 const c=tipo==='pdf'?telaPdf():telaPpt();diapositivos(c,{G,D,t,camisas,emb});
 const nome=(E[t].curto+(D.nac?' '+D.curto:D.simples?' '+D.escalao+(D.fem?' feminino':''):'')).replace(/[^\p{L}\p{N} .-]/gu,'').trim();
 return {filename:`Scouting ${nome} ${G.epoca.replace('/','-')}.${tipo}`,data:await c.fim(`Scouting ${E[t].curto} ${G.epoca}`)};
};
}
