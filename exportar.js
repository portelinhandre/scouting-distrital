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
  img(u,x,y,w,h){u&&s.addImage({data:u,x,y,w,h})},
  texto(t,x,y,w,h,o={}){t=String(t??'');if(!t)return;const z=cabe(t,w,h,o.s||14,o.b||o.t?700:400,'Arial,"Liberation Sans",sans-serif',o.uma);
   s.addText(t,{x,y,w,h,margin:0,fontFace:o.t?'Arial Narrow':'Arial',fontSize:z,bold:!!(o.b||o.t),color:H(o.c||INK),align:{c:'center',r:'right'}[o.a]||'left',valign:{m:'middle',b:'bottom'}[o.v]||'top'})},
  async fim(titulo){p.title=titulo;return p.write({outputType:'blob'})}};
}

function diapositivos(c,{G,D,t,camisas,emb}){
 const E=D.equipas,e=E[t],r=e.reg,C1=e.cor,C2=e.cor2,pl=(n,a,b)=>n+' '+(n===1?a:b);
 const M=['jan.','fev.','mar.','abr.','mai.','jun.','jul.','ago.','set.','out.','nov.','dez.'],dt=d=>{const[a,m,x]=d.split('-').map(Number);return x+' '+M[m-1]},dl=d=>dt(d)+' '+d.slice(0,4);
 const min=m=>m?m+"'":'?';
 if(D.fem){const o=c.texto.bind(c);c.texto=(x,...a)=>o(typeof x==='string'?noFem(x):x,...a)}
 const pag=(tit,sub)=>{c.slide(BR);c.caixa(0,0,.22,7.5,C1);c.caixa(.22,0,.07,7.5,C2);c.texto(tit,LX,.5,LW-1.2,.62,{t:1,s:32,v:'m',uma:1});if(sub)c.texto(sub,LX,1.14,LW-1.2,.34,{s:14,c:MUT,uma:1});c.img(emb[t],13.333-LX-.85,.45,.85,.85)};
 const vd=(x,y,l,s=.28)=>{c.caixa(x,y,s,s,COR[l]);c.texto(l==='A'?'*':l,x,y,s,s,{b:1,s:s*40,c:BR,a:'c',v:'m'})};
 const barra=(tit,x,y,w)=>{c.texto(tit,x,y,w,.36,{t:1,s:18,v:'m',uma:1})};
 const lista=(L,x,y,w,h,f,max=.44)=>{const a=Math.min(max,h/Math.max(1,L.length));L.forEach((v,i)=>{const Y=y+i*a;f(v,x,Y,w,a,i);c.caixa(x,Y+a-.008,w,.008,LIN)});return y+L.length*a};

 const equip=()=>{pag('Equipamentos','Marca: '+(e.marca||PC));const q=e.equipamentos.slice(0,4),w=LW/4;q.forEach((k,i)=>{const x=LX+i*w;c.img(camisas[i],x,1.75,2.25,3.26);c.texto(k.tipo,x,5.12,w-.25,.32,{b:1,s:15,uma:1});c.texto(k.desc,x,5.45,w-.25,.85,{s:13})});
 c.texto((e.equip_nota||'')+' Ilustrações só das cores; a tracejado, o que falta confirmar.',LX,6.42,LW,.66,{s:12,c:MUT})};
 if(D.simples)return simples();
 /* Sub-15 e sub-17: sem nomes de jogadores */
 function simples(){
 const a=e.agora||r,gl=x=>x.gm==null?'–':x.gm+'–'+x.gs,gg=e.agora&&e.agora.gm!=null?e.agora:r;
 c.slide(NOITE);c.caixa(9.03,0,4.31,7.5,C1);c.caixa(9.03,0,.14,7.5,C2);c.img(emb[t],9.86,2.4,2.7,2.7);
 c.texto(`${D.prova}. ${D.assoc}, ${G.epoca}`,LX,.75,7.8,.35,{s:16,c:'#c4d3d4',uma:1});c.texto(e.curto,LX,1.5,7.8,2.5,{t:1,s:80,c:BR,v:'m'});c.texto(e.nome,LX,4.1,7.8,.4,{s:18,c:'#c4d3d4',uma:1});
 [[e.pos?e.pos+'.º':'–',D.nac?'lugar':D.inc?e.pos?'lugar':'por confirmar':`após ${D.jornada} jornadas`],...(r.j==null?[[e.conhecidos,e.conhecidos===1?'resultado conhecido':'resultados conhecidos']]:[[a.pts,`pontos em ${a.j} jogos`],[gl(gg),`golos em ${gg.j} jogos`]])].forEach(([x,b],i)=>{c.texto(x,LX+i*2.6,4.95,2.4,.95,{t:1,s:48,c:BR,v:'b',uma:1});c.texto(b,LX+i*2.6,5.95,2.4,.35,{s:15,c:'#c4d3d4',uma:1})});
 c.texto(D.nac?'Dados atualizados a '+dl(D.atualizado):'Pesquisa de '+dl(D.atualizado)+(e.plantel?'.':'. Sem nomes de jogad'+(D.fem?'oras.':'ores.')),LX,6.75,7.8,.3,{s:12,c:'#9fb4b6'});
 {pag('Classificação',D.inc?D.prova:`${D.prova}, após a ${D.jornada}.ª jornada`);const h=Math.min(.44,4.5/D.ordem.length),lz=i=>(D.linhas||[D.apuram]).includes(i+1),K=[['J',7.1,'j'],['V',7.75,'v'],['E',8.4,'e'],['D',9.05,'d'],['Golos',9.75,0],['Pontos',11.3,'pts']];K.forEach(([k,x])=>c.texto(k,x,1.6,k.length>1?1.1:.5,.28,{s:12,c:MUT,a:'r',v:'m'}));
 D.ordem.forEach((k,i)=>{const q=E[k],Y=1.95+i*h,S=k===t,co=S?BR:INK;if(S)c.caixa(LX-.1,Y,LW+.2,h,C1);c.texto(D.inc?q.pos??'–':i+1,LX,Y,.4,h,{s:15,c:co,v:'m',b:S});c.img(emb[k],LX+.5,Y+.04,h-.08,h-.08);c.texto(q.curto,LX+1.05,Y,5,h,{s:15,c:co,v:'m',b:S,uma:1});K.forEach(([H,x,f])=>c.texto(f?q.reg[f]??'–':gl(q.reg),x,Y,H.length>1?1.1:.5,h,{s:15,c:co,v:'m',a:'r',b:S||f==='pts'}));c.caixa(LX-.1,Y+h-.008,LW+.2,lz(i)?.03:.008,lz(i)?INK:LIN)});
 c.texto(D.zona,LX,6.55,LW,.55,{s:12,c:MUT})}
 {pag('Números e leitura',D.inc?r.j==null?'Números por confirmar':`Em ${pl(r.j,'jogo','jogos')}`:`Após a ${D.jornada}.ª jornada, em ${pl(r.j,'jogo','jogos')}`);[[r.j==null?'–':`${r.v}-${r.e}-${r.d}`,'vitórias, empates, derrotas'],[r.pts??'–','pontos'],[r.gm??'–','golos marcados'+(r.gm==null?', por confirmar':e.ratq?`, ${e.ratq}.º ataque`:'')],[r.gs??'–','golos sofridos'+(r.gs==null?', por confirmar':e.rdef?`, ${e.rdef}.ª defesa`:'')]].forEach(([x,b],i)=>{const X=LX+i*LW/4;c.texto(x,X,1.5,LW/4-.2,.85,{t:1,s:44,v:'b',uma:1});c.texto(b,X,2.4,LW/4-.2,.3,{s:13,c:MUT,uma:1})});
 if(e.agora)c.texto(`Entretanto: ${a.pts} pontos em ${a.j} jogos${a.gm!=null?`, com ${a.v}-${a.e}-${a.d} e golos ${gl(a)}`:''}.`,LX,2.85,LW,.35,{s:15,b:1,uma:1});
 if(e.distancia)c.texto(e.distancia,LX,2.88,LW,.34,{s:15,b:1,uma:1});if(e.nota)c.texto(e.nota,LX,6.86,LW,.5,{s:12,c:MUT});
 const w=(LW-.4)/2,ph=e.nota?3.35:3.55;[['Pontos fortes',e.fortes.length?e.fortes:['Os números ainda não mostram um ponto forte claro.'],C1,BR],['A vigiar',e.vigiar.length?e.vigiar:['Sem alertas nos números.'],ALT,INK]].forEach(([k,L,f,ct],i)=>{const X=LX+i*(w+.4);c.caixa(X,3.4,w,ph,f);c.texto(k,X+.3,3.55,w-.6,.45,{t:1,s:22,c:ct,v:'m'});L.forEach((v,j)=>c.texto(v,X+.3,4.1+j*(L.length>5?.43:.53),w-.6,L.length>5?.4:.48,{s:16,c:ct,uma:1}))})}
 if(D.nac){pag('Casa, fora e momento');const w=(LW-.4)/2,f=x=>x.j?[pl(x.pts,'ponto','pontos'),`${pl(x.j,'jogo','jogos')}: ${x.v} V, ${x.e} E, ${x.d} D. Golos ${x.gm}–${x.gs}.`]:['–','Ainda sem jogos.'];
 [['Em casa',f(e.casa),C1,BR],['Fora',f(e.fora),ALT,INK]].forEach(([k,x,co,ct],i)=>{const X=LX+i*(w+.4);c.caixa(X,1.45,w,2.2,co);c.texto(k,X+.3,1.62,w-.6,.35,{b:1,s:16,c:ct});c.texto(x[0],X+.3,2,w-.6,.8,{t:1,s:36,c:ct,v:'m',uma:1});c.texto(x[1],X+.3,2.9,w-.6,.5,{s:15,c:ct})});
 const v=(LW-.8)/3;[['Contra o top 4 atual',f(e.top4)],['Sem sofrer golos',[pl(e.zeros,'jogo','jogos'),`${e.branco?`Ficou em branco em ${pl(e.branco,'jogo','jogos')}.`:'Marcou em todos os jogos.'}`]],['Últimos cinco jogos',f(e.u5)]].forEach(([k,x],i)=>{const X=LX+i*(v+.4);c.texto(k,X,3.95,v,.35,{b:1,s:16});c.texto(x[0],X,4.32,v,.7,{t:1,s:28,v:'m',uma:1});c.texto(x[1],X,5.05,v,.35,{s:14,c:MUT,uma:1})});
 const u=e.res.slice(-5),q=(LW-.8)/5;u.forEach((x,i)=>{const X=LX+i*(q+.2);c.caixa(X,5.7,q,1.2,ALT);c.caixa(X,5.7,.09,1.2,COR[x.r]);c.img(emb[x.adv],X+.22,5.82,.5,.5);c.texto(x.golos?x.golos.join('–'):'–',X+.8,5.8,.85,.54,{t:1,s:22,v:'m'});vd(X+q-.4,5.93,x.r,.28);c.texto(`${E[x.adv].curto} (${x.casa?'casa':'fora'})`,X+.22,6.42,q-.32,.36,{s:13,v:'m',uma:1})})}
 {pag('Resultados jogo a jogo',D.nac?'Por ordem de data':D.final?`Marcadores conhecidos: ${e.res.filter(x=>x.golos).length} de ${r.j}`+(e.res.some(x=>x.ded)?'; das contas da tabela: '+e.res.filter(x=>x.ded).map(x=>'J'+x.j).join(', '):''):D.inc?'Só os jogos que se conhecem':`Conhecem-se ${e.conhecidos} de ${e.res.length} resultados`);const h=Math.ceil(e.res.length/2),w=(LW-.6)/2;[e.res.slice(0,h),e.res.slice(h)].forEach((L,i)=>lista(L,LX+i*(w+.6),1.7,w,4.9,(x,X,Y,W,A)=>{c.texto(x.j?'J'+x.j:'J –',X,Y,.45,A,{s:12,c:MUT,v:'m'});c.texto(x.data?dt(x.data):'Data –',X+.5,Y,.85,A,{s:12,c:MUT,v:'m',uma:1});c.img(emb[x.adv],X+1.4,Y+(A-.32)/2,.32,.32);c.texto(E[x.adv].curto+(x.of?` (conta ${x.of.join('–')})`:''),X+1.85,Y,W-3.9,A,{s:14,b:1,v:'m',uma:1});c.texto(x.casa?'casa':'fora',X+W-2,Y,.55,A,{s:12,c:MUT,v:'m'});if(x.golos){c.texto(x.golos.join('–'),X+W-1.35,Y,.8,A,{t:1,s:17,v:'m',a:'c'});vd(X+W-.32,Y+(A-.28)/2,x.r,.28)}else{c.texto('por confirmar',X+W-1.45,Y,x.r?1.08:1.45,A,{s:12,c:MUT,v:'m',a:'r',uma:1});if(x.r)vd(X+W-.32,Y+(A-.28)/2,x.r,.28)}},.55));
 if(!D.nac)c.texto(D.final?'Algumas datas são as da jornada; o jogo pode ter mudado de dia. Os desfechos sem marcador saem das contas da tabela.':D.jovem?'As datas são as dos jogos; alguns foram jogados fora da jornada.':D.fim?'As datas são as da jornada; alguns jogos podem ter mudado de dia.':'Nos jogos por confirmar, a data é a de referência da jornada.',LX,6.8,LW,.3,{s:12,c:MUT})}
 if(e.equipamentos)equip();
 if(e.plantel){const m=e.plantel.some(x=>x.j!=null),w=(LW-.9)/4,M=e.marcadores||[],q=(LW-.6)/2,h=Math.ceil(M.length/2),mx=M[0]?.[1]||1;
 pag('Plantel',!e.plantel.length?'':m?`Jogadores utilizados na ${D.fem?D.prova:'Liga 3'}, com jogos e minutos. Dados de ${dl(D.data_jog)}.${e.omitidos?` Mais ${e.omitidos} sem nome: menores ou idade por confirmar.`:''}`:`Fonte: ${e.plantel_fonte}. ${e.parcial?'Lista parcial: faltam jogadores.':'Pode haver entradas e saídas mais recentes.'}${e.omitidos?` Mais ${e.omitidos} sem nome: menores ou idade por confirmar.`:''}`);
 if(!e.plantel.length)c.texto('Plantel por confirmar.',LX,1.7,LW,.4,{s:18});else[['GR','Guarda-redes'],['DEF','Defesas'],['MED','Médios'],['AVA','Avançados']].forEach(([k,n],i)=>{const X=LX+i*(w+.3),L=e.plantel.filter(x=>x.setor===k);barra(n,X,1.7,w);if(!L.length)return c.texto(PC,X,2.2,w,.35,{s:14,c:MUT});lista(L,X,2.15,w,e.plantel.some(x=>!x.setor)?4.3:4.75,(x,X,Y,W,a)=>{const s=Math.min(14,a*40),r=m?`${x.j} j, ${x.min}'`:x.g?pl(x.g,'golo','golos'):'',z=m?.95:.65;if(x.num!=null)c.texto(x.num,X,Y,.35,a,{s:Math.min(12,s),v:'m',c:MUT});const d=x.num!=null?.38:0;c.texto(x.nome,X+d,Y,W-d-(r?z:0),a,{s,v:'m',uma:1});if(r)c.texto(r,X+W-z,Y,z,a,{s:Math.min(12,s),v:'m',a:'r',c:MUT,uma:1})},.4)});
 {const z=e.plantel.filter(x=>!x.setor);if(z.length)c.texto('Posição por confirmar: '+z.map(x=>x.nome).join(', ')+'.',LX,6.55,LW,.5,{s:13,c:MUT})}
 if(e.marcadores){pag('Marcadores',M.length?`${pl(M.reduce((a,x)=>a+x[1],0),'golo','golos')} com autor conhecido, em ${r.gm} da equipa${D.nac?'':' na primeira fase'}. Dados de ${dl(D.data_jog)}.`:'');M.length?[M.slice(0,h),M.slice(h)].forEach((L,i)=>L.length&&lista(L,LX+i*(q+.6),1.8,q,4.9,([n,g],X,Y,W,a)=>{c.texto(n,X,Y,W*.52,a,{s:16,v:'m',uma:1});c.caixa(X+W*.55,Y+a*.3,W*.34*g/mx,a*.4,GM);c.texto(g,X+W-.5,Y,.5,a,{t:1,s:18,v:'m',a:'r'})},.5)):c.texto('Marcadores por confirmar.',LX,1.7,LW,.4,{s:18})}}
 {const T=e.tecnica,w=(LW-.6)/2;pag('Equipa técnica','Época '+G.epoca);if(!T.length)c.texto('Por confirmar para 2026/27.',LX,1.7,LW,.4,{s:18});else{if(!T.some(x=>/^Treinadora?$/.test(x.funcao)))c.texto('Treinador principal por confirmar.',LX,1.5,LW,.35,{s:15,c:MUT});T.forEach((x,i)=>{const X=LX+(i%2)*(w+.6),Y=2+Math.floor(i/2)*1.1;c.texto(x.nome,X,Y,w,.42,{s:20,b:1,v:'m',uma:1});c.texto(x.funcao==='Equipa técnica'?'Função por confirmar':x.funcao,X,Y+.44,w,.32,{s:14,c:MUT,uma:1});c.caixa(X,Y+.92,w,.008,LIN)})}}
 if(e.f3){const f=e.f3,ca=f.fase==='campeao',F=G.f3[D.f3],P=F[ca?'campeao':'manutencao'],nm=k=>F.eq[k].curto,z=f.reg,J=[...f.jogos.filter(g=>g.golos).slice(-3),...f.jogos.filter(g=>!g.golos&&!(g.data<F.atualizado)).slice(0,4)];c.slide(NOITE);c.caixa(0,7.22,13.333,.28,C2);c.texto(F.nome+(ca?': '+(F.fem?F.tc:(F.tc||'Apuramento de campeão').toLowerCase()):': '+(F.tm?(F.fem?F.tm:F.tm[0].toLowerCase()+F.tm.slice(1)):'manutenção e descida')),LX,.55,LW,.75,{t:1,s:36,c:BR,v:'m',uma:1});
 c.texto(z?`${z.pos}.º lugar, ${pl(z.pts,'ponto','pontos')} em ${pl(z.j,'jogo','jogos')}. Golos ${z.gm}–${z.gs}.`:P.texto,LX,1.5,LW,1.15,{s:18,c:'#c4d3d4'});
 if(f.adv.length){c.texto('Adversários',LX,2.9,LW,.4,{b:1,s:18,c:C2});const w=LW/3;f.adv.forEach((k,i)=>c.texto(nm(k),LX+i%3*w,3.4+Math.floor(i/3)*.42,w-.2,.4,{s:18,c:BR,uma:1}))}
 J.forEach((g,i)=>c.texto(`${g.data?dt(g.data):'J'+g.j}: ${nm(g.casa)} ${g.golos?g.golos.join('–'):'–'} ${nm(g.fora)}`,LX+(i%2)*LW/2,5.1+Math.floor(i/2)*.42,LW/2-.2,.4,{s:16,c:'#c4d3d4',uma:1}))}
 else if(e.proximos[0]){const n=e.proximos[0];c.slide(NOITE);c.caixa(0,7.22,13.333,.28,C2);c.texto('Próximo jogo',0,.55,13.333,.7,{t:1,s:36,c:BR,a:'c',v:'m'});if(n){[n.casa?t:n.adv,n.casa?n.adv:t].forEach((k,i)=>{const x=1+i*6.33,q=E[k],z=q.agora||q.reg;c.img(emb[k],x+1.55,1.6,1.9,1.9);c.texto(q.curto,x,3.65,5,.65,{t:1,s:30,c:BR,a:'c',v:'m',uma:1});c.texto(D.inc?q.pos?q.pos+'.º lugar':'Lugar por confirmar':`${q.pos}.º ${D.nac?'lugar':`após ${D.jornada} jornadas`}, ${pl(z.pts,'ponto','pontos')} em ${z.j} jogos`,x,4.32,5,.32,{s:15,c:'#c4d3d4',a:'c',uma:1})});c.texto('vs',6.17,2.3,1,.6,{t:1,s:28,c:'#c4d3d4',a:'c',v:'m'});c.texto(`${n.j?n.j+'.ª jornada, ':''}${dl(n.data)}${n.hora?', '+n.hora+'\nCampo por confirmar':'\nHora e campo por confirmar'}`,1,5.2,11.333,.75,{b:1,s:18,c:BR,a:'c'});const z=e.proximos[1];if(z)c.texto(`Depois: ${E[z.adv].curto} (${z.casa?'casa':'fora'}, ${dt(z.data)})`,1,6.3,11.333,.4,{s:14,c:'#c4d3d4',a:'c'})}}
 }

 /* 1. Capa */
 c.slide(NOITE);c.caixa(9.03,0,4.31,7.5,C1);c.caixa(9.03,0,.14,7.5,C2);c.img(emb[t],9.86,2.4,2.7,2.7);
 c.texto(`${D.prova}. ${D.assoc||G.assoc}, ${D.simples?'':G.escalao.toLowerCase()+', '}${G.epoca}`,LX,.75,7.8,.35,{s:16,c:'#c4d3d4',uma:1});
 c.texto(e.curto,LX,1.5,7.8,2.5,{t:1,s:80,c:BR,v:'m'});c.texto(e.nome,LX,4.1,7.8,.4,{s:18,c:'#c4d3d4',uma:1});
 [[e.pos+'.º','lugar'],[r.pts,'pontos'],[r.gm+'–'+r.gs,'golos']].forEach(([a,b],i)=>{c.texto(a,LX+i*2.6,4.95,2.4,.95,{t:1,s:48,c:BR,v:'b',uma:1});c.texto(b,LX+i*2.6,5.95,2.4,.35,{s:16,c:'#c4d3d4'})});
 c.texto('Dados atualizados a '+dl(G.atualizado),LX,6.75,7.8,.3,{s:12,c:'#9fb4b6'});

 /* 2. Equipamentos */
 equip();

 /* 3. Equipa técnica */
 if(e.tecnica.length){pag('Equipa técnica de '+e.treinador);const w=(LW-.6)/3,n=Math.ceil(e.tecnica.length/3),h=Math.min(1.5,(5.3-.25*(n-1))/n);e.tecnica.forEach((x,i)=>{const X=LX+(i%3)*(w+.3),Y=1.85+Math.floor(i/3)*(h+.25);c.caixa(X,Y,w,h,ALT);c.texto(x.nome,X+.25,Y+.15,w-.5,h/2-.1,{b:1,s:20,v:'b',uma:1});c.texto(x.funcao,X+.25,Y+h/2+.08,w-.5,h/2-.15,{s:14,c:MUT})})}

 /* 4. Plantel */
 {const J=x=>x.tit+x.sup?x.tit+(x.sup?'+'+x.sup:''):'–',li=(x,X,Y,w,a)=>{const s=Math.min(14,a*40);c.texto(x.nome,X,Y,w-.62,a,{s,v:'m',uma:1,c:x.tit+x.sup?INK:MUT});c.texto(J(x),X+w-.6,Y,.6,a,{s:Math.min(12,s),v:'m',a:'r',c:MUT,uma:1})},g=k=>e.plantel.filter(x=>x.setor===k),sp=e.plantel.filter(x=>!x.setor);
 pag('Plantel',`Jogos a titular + como suplente utilizado, em ${pl(e.fichas,'ficha','fichas')} do campeonato.${e.pos_fonte?' Posições segundo o '+e.pos_fonte+'.':''}${e.tem_setores?'':' Só os guarda-redes estão confirmados.'}`);
 if(e.tem_setores){const w=(LW-.9)/4,f=sp.length?4.1:5.05;[['GR','Guarda-redes'],['DEF','Defesas'],['MED','Médios'],['AVA','Avançados']].forEach(([k,n],i)=>{const X=LX+i*(w+.3);barra(n,X,1.7,w);lista(g(k),X,2.15,w,f,li,.4)});
  if(sp.length)c.texto('Também utilizados, posição por confirmar: '+sp.map(x=>`${x.nome} (${J(x)})`).join(', ')+'.',LX,6.42,LW,.7,{s:12,c:MUT})}
 else{const w=(LW-.9)/4;barra('Guarda-redes',LX,1.7,w);lista(g('GR'),LX,2.15,w,5,li,.4);barra('Jogadores de campo, do mais ao menos utilizado',LX+w+.3,1.7,w*3);const n=Math.ceil(sp.length/3);[0,1,2].forEach(i=>lista(sp.slice(i*n,i*n+n),LX+(i+1)*(w+.3),2.15,w,5,li,.4))}}

 /* 5. Jogadores a seguir */
 {pag('Jogadores a seguir');const w=(LW-.8)/3,m=e.marcadores.slice(0,10),mx=m[0]?.[1]||1,u=[...e.plantel].filter(x=>x.tit+x.sup).sort((a,b)=>b.tit-a.tit||b.sup-a.sup).slice(0,10);
 barra('Marcadores',LX,1.55,w);m.length?lista(m,LX,2.05,w,4.6,([n,q,p],x,y,W,a)=>{c.texto(n+(p?` (${p} gp)`:''),x,y,W*.58,a,{s:14,v:'m',uma:1});c.caixa(x+W*.6,y+a*.3,W*.28*q/mx,a*.4,GM);c.texto(q,x+W-.45,y,.45,a,{t:1,s:17,v:'m',a:'r'})}):c.texto('Sem golos.',LX,2.05,w,.4);
 const X=LX+w+.4;barra('Mais utilizados',X,1.55,w);lista(u,X,2.05,w,4.6,(v,x,y,W,a)=>{c.texto(v.nome,x,y,W-1.2,a,{s:14,v:'m',uma:1});c.texto(v.tit+(v.sup?'+'+v.sup:'')+(v.tit+v.sup===1&&!v.sup?' jogo':' jogos'),x+W-1.2,y,1.2,a,{s:12,v:'m',a:'r',c:MUT,uma:1})});
 const Z=X+w+.4;barra('Expulsões',Z,1.55,w);e.vermelhos.length?lista(e.vermelhos,Z,2.05,w,4.6,(v,x,y,W,a)=>{c.texto(v.nome,x,y,W-1.2,a,{s:14,v:'m',uma:1});c.texto(`${min(v.min)}, J${v.j}`,x+W-1.2,y,1.2,a,{s:12,v:'m',a:'r',c:MUT,uma:1})}):c.texto('Nenhuma nas fichas.',Z,2.05,w,.4);
 c.texto('gp: golos de penálti. J: jornada. Amarelos: as fichas usadas não os trazem.',LX,6.85,LW,.28,{s:12,c:MUT})}

 /* 6. Classificação */
 {pag('Classificação',`${D.prova}, após ${D.jornada} jornadas`);const n=D.ordem.length,a=Math.min(.36,4.75/n),K=[['J',7.1,'j'],['V',7.75,'v'],['E',8.4,'e'],['D',9.05,'d'],['Golos',9.75,0],['Pontos',11.3,'pts']],s=Math.min(13,a*41);
 K.forEach(([k,x])=>c.texto(k,x,1.55,k.length>1?1.1:.5,.28,{s:12,c:MUT,a:'r',v:'m'}));
 D.ordem.forEach((k,i)=>{const q=E[k],Y=1.87+i*a,S=k===t,co=S?BR:INK;if(S)c.caixa(LX-.1,Y,LW+.2,a,C1);c.texto(i+1,LX,Y,.4,a,{s,c:co,v:'m',b:S});c.img(emb[k],LX+.5,Y+.02,a-.04,a-.04);c.texto(q.curto+(q.reg.adm?' *':''),LX+1,Y,4.8,a,{s,c:co,v:'m',b:S,uma:1});K.forEach(([h,x,f])=>c.texto(f?q.reg[f]:q.reg.gm+'–'+q.reg.gs,x,Y,h.length>1?1.1:.5,a,{s,c:co,v:'m',a:'r',b:S||f==='pts'}));c.caixa(LX-.1,Y+a-.008,LW+.2,i+1===D.apuram?.03:.008,i+1===D.apuram?INK:LIN)});
 const ad=D.ordem.filter(k=>E[k].reg.adm);c.texto(`${D.zona} ${ad.length?`* ${ad.map(k=>E[k].curto).join(', ')}: ${D.adm} `:''}${D.golos_nota||''}`,LX,6.7,LW,.55,{s:12,c:MUT})}

 /* 7. Números */
 {pag('Números da época');[[`${r.v}-${r.e}-${r.d}`,'vitórias, empates, derrotas'],[r.gm,`golos marcados, ${e.ratq}.º ataque`],[r.gs,`golos sofridos, ${e.rdef}.ª defesa`],[e.zeros,(e.zeros===1?'jogo':'jogos')+' sem sofrer golos']].forEach(([a,b],i)=>{const x=LX+i*LW/4;c.texto(a,x,1.35,LW/4-.2,.85,{t:1,s:44,v:'b',uma:1});c.texto(b,x,2.25,LW/4-.2,.3,{s:13,c:MUT,uma:1})});
 const P=['1–15','16–30','31–45','46–60','61–75','76–90'],mx=Math.max(1,...e.gm,...e.gs),W=7.7,b=5.95,H=2.25;barra('Golos por período do jogo',LX,2.85,4);c.caixa(LX+4.6,2.97,.14,.14,GM);c.texto('Marcados',LX+4.82,2.87,1,.34,{s:12,v:'m'});c.caixa(LX+6,2.97,.14,.14,GS);c.texto('Sofridos',LX+6.22,2.87,1,.34,{s:12,v:'m'});
 P.forEach((p,i)=>{const x=LX+i*W/6;[[e.gm[i],GM,.18],[e.gs[i],GS,.64]].forEach(([v,co,o])=>{const h=H*v/mx;c.caixa(x+o,b-h,.42,h,co);c.texto(v,x+o,b-h-.3,.42,.28,{b:1,s:13,a:'c',v:'b'})});c.texto(p,x,b+.07,1.24,.3,{s:12,c:MUT,a:'c'})});c.caixa(LX,b,W,.012,MUT);
 const pico=a=>{const m=Math.max(...a);return m?[a.map((v,i)=>v===m?P[i]:0).filter(Boolean).join(', ').replace(/, ([^,]*)$/,' e $1'),pl(m,'golo','golos')+(a.filter(v=>v===m).length>1?' em cada período':'')]:['–','sem golos']};
 [['Quando marca mais',pico(e.gm),2.85],['Quando sofre mais',pico(e.gs),4.7]].forEach(([k,[a,q],y])=>{const x=LX+8.15,w=LW-8.15;c.caixa(x,y,w,1.65,ALT);c.texto(k,x+.2,y+.13,w-.4,.3,{b:1,s:13});c.texto(a,x+.2,y+.45,w-.4,.72,{t:1,s:28,v:'m',uma:1});c.texto(q,x+.2,y+1.22,w-.4,.3,{s:13,c:MUT})});
 c.texto(`Minutos de jogo; os descontos contam no período respetivo.${e.sem_minuto?` ${pl(e.sem_minuto,'golo sem minuto conhecido não entra','golos sem minuto conhecido não entram')} no gráfico.`:''}${e.sem_ficha?` Falta a ficha de ${pl(e.sem_ficha,'jogo','jogos')}.`:''}`,LX,6.6,LW,.5,{s:12,c:MUT})}

 /* 8. Resultados */
 {pag('Resultados jogo a jogo','Por ordem de data');const h=Math.ceil(e.res.length/2),w=(LW-.6)/2;[e.res.slice(0,h),e.res.slice(h)].forEach((L,i)=>lista(L,LX+i*(w+.6),1.7,w,5.2,(x,X,Y,W,a)=>{const s=Math.min(14,a*40),z=Math.min(.3,a-.06);c.texto('J'+x.j,X,Y,.45,a,{s:Math.min(12,s),c:MUT,v:'m'});c.texto(dt(x.data),X+.48,Y,.8,a,{s:Math.min(12,s),c:MUT,v:'m',uma:1});c.img(emb[x.adv],X+1.32,Y+(a-z)/2,z,z);c.texto(E[x.adv].curto,X+1.75,Y,W-3.7,a,{s,b:1,v:'m',uma:1});c.texto(x.casa?'casa':'fora',X+W-1.9,Y,.55,a,{s:Math.min(12,s),c:MUT,v:'m'});c.texto(x.golos?x.golos.join('–'):'–',X+W-1.3,Y,.8,a,{t:1,s:Math.min(18,a*44),v:'m',a:'c'});vd(X+W-.32,Y+(a-z)/2,x.r,z)},.62));
 if(e.res.some(x=>x.r==='A'))c.texto('* Derrota administrativa.',LX,6.95,LW,.28,{s:12,c:MUT})}

 /* 9. Casa e fora, primeiro golo, top 4 */
 {pag('Casa, fora e contexto');const w=(LW-.4)/2,q=(k,x,X,Y,co,ct)=>{c.caixa(X,Y,w,2.35,co);c.texto(k,X+.3,Y+.2,w-.6,.35,{b:1,s:16,c:ct});c.texto(x[0],X+.3,Y+.6,w-.6,.8,{t:1,s:36,c:ct,v:'m',uma:1});c.texto(x[1],X+.3,Y+1.5,w-.6,.65,{s:15,c:ct})},f=x=>[pl(x.pts,'ponto','pontos'),`${pl(x.j,'jogo','jogos')}: ${x.v} V, ${x.e} E, ${x.d} D. Golos ${x.gm}–${x.gs}.`],o=x=>[x.n?`${x.v} V, ${x.e} E, ${x.d} D`:'–',x.n?`em ${pl(x.n,'jogo','jogos')}`:'ainda não aconteceu'];
 q('Em casa',f(e.casa),LX,1.45,C1,BR);q('Fora',f(e.fora),LX+w+.4,1.45,ALT,INK);
 const v=(LW-.8)/3;[['Quando marca primeiro',o(e.primeiro)],['Quando sofre primeiro',o(e.sofre1)],['Contra o top 4 atual',e.top4.j?f(e.top4):['–','Ainda não jogou com nenhuma.']]].forEach(([k,x],i)=>{const X=LX+i*(v+.4);c.texto(k,X,4.3,v,.35,{b:1,s:16});c.texto(x[0],X,4.7,v,.75,{t:1,s:28,v:'m',uma:1});c.texto(x[1],X,5.5,v,.8,{s:14,c:MUT})})}

 /* 10. Forma recente */
 {const u=e.res.slice(-5),w=(LW-.8)/5;pag('Forma recente',`${pl(e.u5.pts,'ponto','pontos')} nos últimos ${u.length} jogos, golos ${e.u5.gm}–${e.u5.gs}`);
 u.forEach((x,i)=>{const X=LX+i*(w+.2);c.caixa(X,1.85,w,4.5,ALT);c.caixa(X,1.85,w,.62,COR[x.r]);c.texto({V:'Vitória',E:'Empate',D:'Derrota',A:'Derrota adm.'}[x.r],X,1.85,w,.62,{b:1,s:17,c:BR,a:'c',v:'m',uma:1});c.img(emb[x.adv],X+(w-1.05)/2,2.75,1.05,1.05);c.texto(x.golos?x.golos.join('–'):'–',X,3.95,w,.8,{t:1,s:36,a:'c',v:'m'});c.texto(E[x.adv].curto,X+.1,4.8,w-.2,.62,{b:1,s:15,a:'c',v:'m'});c.texto(`${x.casa?'casa':'fora'}, J${x.j}, ${dt(x.data)}`,X+.05,5.55,w-.1,.4,{s:12,c:MUT,a:'c',uma:1})})}

 /* 11. Taça */
 if(e.taca){pag(e.taca.titulo);lista(e.taca.jogos,LX,1.7,LW,4.3,([d,a,g,x],X,Y,W,h)=>{c.texto(d,X,Y,1.3,h,{s:14,c:MUT,v:'m',uma:1});c.texto(a,X+1.4,Y,W-4,h,{b:1,s:17,v:'m',uma:1});c.texto(g,X+W-2.2,Y,1.5,h,{t:1,s:20,v:'m',a:'c',uma:1});vd(X+W-.34,Y+(h-.3)/2,x,.3)},.7);c.texto(e.taca.seguinte,LX,6.2,LW,.8,{s:15})}

 /* 12. Último jogo */
 {const x=[...e.res].reverse().find(x=>x.r!=='A'),g=x&&D.jogos[x.id];if(g){pag(`Último jogo: ${E[g.casa].curto} ${g.golos?g.golos.join('–'):'–'} ${E[g.fora].curto}`,`${g.j}.ª jornada, ${dl(g.data)}. ${g.campo}. Árbitro: ${g.arbitro||PC}`);
 const w=3.7;[g.casa,g.fora].forEach((k,i)=>{const X=LX+i*(w+.35),o=g.onzes?.[k];c.img(emb[k],X,1.68,.42,.42);c.texto(E[k].curto,X+.55,1.68,w-.55,.42,{t:1,s:18,v:'m',uma:1});if(o){lista(o.titulares,X,2.2,w,3.75,(n,a,Y,W,h,j)=>{c.texto(j+1,a,Y,.35,h,{s:12,c:MUT,v:'m'});c.texto(n,a+.4,Y,W-.4,h,{s:14,v:'m',uma:1})},.345);c.texto('Entraram: '+(o.suplentes.join(', ')||'ninguém')+'.',X,6.1,w,.62,{s:12,c:MUT})}else c.texto('Onze: '+PC,X,2.3,w,.4)});
 const X=LX+2*(w+.35),W=LW-2*(w+.35);barra('Golos',X,1.7,W);const m=g.marcadores;m.length?lista(m,X,2.2,W,g.vermelhos.length?2.9:3.9,(v,a,Y,Q,h)=>{c.texto(min(v.min),a,Y,.65,h,{t:1,s:14,v:'m'});c.texto((v.nome||(v.tipo==='ag'?'Autogolo':PC))+(v.tipo==='gp'?' (penálti)':v.tipo==='ag'&&v.nome?' (autogolo)':''),a+.68,Y,Q-1.1,h,{s:14,v:'m',uma:1});c.img(emb[v.eq],a+Q-Math.min(.3,h),Y+.02,Math.min(.3,h-.04),Math.min(.3,h-.04))},.42):c.texto(g.golos&&!g.sem_ficha?'Sem golos.':PC,X,2.2,W,.4);
 if(g.vermelhos.length){barra('Expulsões',X,5.25,W);c.texto(g.vermelhos.map(v=>`${v.nome} (${E[v.eq].curto}), ${min(v.min)}`).join('\n'),X,5.68,W,1.05,{s:13})}
 c.texto(g.nota||'Ordem da ficha. Só o número 1 indica posição; o sistema tático não vem na ficha.',LX,6.85,LW,.3,{s:12,c:MUT})}}

 /* 13. Pontos fortes e a vigiar */
 {pag('Pontos fortes e a vigiar');const w=(LW-.4)/2,h=e.nota?4.65:5.4;[['Pontos fortes',e.fortes.length?e.fortes:['Os números ainda não mostram um ponto forte claro.'],C1,BR],['A vigiar',e.vigiar.length?e.vigiar:['Sem alertas nos números.'],ALT,INK]].forEach(([k,L,f,ct],i)=>{const X=LX+i*(w+.4);c.caixa(X,1.45,w,h,f);c.texto(k,X+.3,1.62,w-.6,.45,{t:1,s:22,c:ct,v:'m'});const a=Math.min(.95,(h-.85)/L.length);L.forEach((v,j)=>c.texto(v,X+.3,2.2+j*a,w-.6,a-.1,{s:16,c:ct}))});if(e.nota)c.texto(e.nota,LX,6.25,LW,.85,{s:13,c:MUT})}

 /* 14. Próximo jogo */
 {const n=e.proximos[0];c.slide(NOITE);c.caixa(0,7.22,13.333,.28,C1);c.texto('Próximo jogo',0,.55,13.333,.7,{t:1,s:36,c:BR,a:'c',v:'m'});
 if(n){[n.casa?t:n.adv,n.casa?n.adv:t].forEach((k,i)=>{const x=1+i*6.33,q=E[k];c.img(emb[k],x+1.55,1.6,1.9,1.9);c.texto(q.curto,x,3.65,5,.65,{t:1,s:30,c:BR,a:'c',v:'m',uma:1});c.texto(`${q.pos}.º lugar, ${pl(q.reg.pts,'ponto','pontos')}. Golos ${q.reg.gm}–${q.reg.gs}`,x,4.32,5,.32,{s:15,c:'#c4d3d4',a:'c'});const f=q.forma,z=.3,g=.07,X=x+2.5-(f.length*(z+g)-g)/2;f.forEach((l,j)=>vd(X+j*(z+g),4.75,l,z))});c.texto('vs',6.17,2.3,1,.6,{t:1,s:28,c:'#c4d3d4',a:'c',v:'m'});
 c.texto(`${n.j}.ª jornada, ${dl(n.data)}${n.hora?', '+n.hora:', hora por confirmar'}\n${n.campo}`,1,5.4,11.333,.75,{b:1,s:18,c:BR,a:'c'});const z=e.proximos.slice(1);if(z.length)c.texto('Depois: '+z.map(x=>`${E[x.adv].curto} (${x.casa?'casa':'fora'}, ${dt(x.data)})`).join(' e '),1,6.35,11.333,.4,{s:14,c:'#c4d3d4',a:'c'})}
 else c.texto(D.seguinte||PC,1,3,11.333,1,{s:18,c:BR,a:'c'})}
}

/* camisa(k,i) devolve o SVG da página; aqui passa a imagem com cores fixas. */
window.exportarScouting=async({G,D,t,tipo,camisa,src=k=>`emblemas/${k}.png`})=>{
 await Promise.all([...LIBS[tipo].map(script),...(document.fonts?['600 20px Oswald','400 16px "Public Sans"','700 16px "Public Sans"'].map(f=>document.fonts.load(f).catch(()=>0)):[])]);
 const emb={},E=D.equipas;
 await Promise.all(D.ordem.map(async k=>{emb[k]=await imagem(src(k),k===t?376:188,k===t?376:188)}));
 const camisas=await Promise.all((E[t].equipamentos||[]).slice(0,4).map((k,i)=>{const s=camisa(k,'x'+i).replace(/var\(--mut\)/g,MUT).replace(/viewBox="0 0 200 \d+"/,'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 290" width="600" height="870"');return imagem('data:image/svg+xml;charset=utf-8,'+encodeURIComponent(s),600,870)}));
 const c=tipo==='pdf'?telaPdf():telaPpt();diapositivos(c,{G,D,t,camisas,emb});
 const nome=(E[t].curto+(D.nac?' '+D.curto:D.simples?' '+D.escalao+(D.fem?' feminino':''):'')).replace(/[^\p{L}\p{N} .-]/gu,'').trim();
 return {filename:`Scouting ${nome} ${G.epoca.replace('/','-')}.${tipo}`,data:await c.fim(`Scouting ${E[t].curto} ${G.epoca}`)};
};
}
