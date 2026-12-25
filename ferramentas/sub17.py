# Constrói sub17.json (Nacional Sub-17, I Divisão) a partir de base/sub17.json: primeira fase (concluída) e segunda fase. Sem nomes de jogadores, por serem menores.
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');B=json.load(open(os.path.join(R,'base/sub17.json'),encoding='utf-8'))
hoje=sys.argv[1] if len(sys.argv)>1 else B['atualizado'];erros=[];out=[];K=lambda t:'S17-'+t
pl=lambda n,a,b:f"{n} {a if n==1 else b}"
tem=lambda t:os.path.exists(os.path.join(R,'emblemas',K(t)+'.png'))
# equipamentos do mesmo clube, já na plataforma (a página copia-os da equipa sénior)
from equip_jovens import eqj
KIT=dict(BRA='NAC-BRB',VSC='NAC-VSB',PAC='NAC-PAC',BEM='NAC-BEI',VFC='NAC-VFC',ALV='NAC-ALB',REA='NAC-REA',AMO='NAC-AMO')
F=B['fase2'];FA=dict(campeao=F['campeao'],manut=F['manutencao']);nomes={t:(n,c) for S in B['series'] for t,n,c in S['equipas']};onde={t:S['serie'] for S in B['series'] for t,_,_ in S['equipas']}
fase={t:k for k,f in FA.items() for t in f['equipas']}
if len(fase)!=20 or set(fase)!=set(nomes) or any(len(f['equipas'])!=10 for f in FA.values()): erros.append('segunda fase: cada equipa tem de estar numa só das duas metades de 10')
for k,f in FA.items():
    for j,d,a,b,g in f['jogos']:
        if fase.get(a)!=k or fase.get(b)!=k or a==b: erros.append(f'jogo da segunda fase com equipas erradas: {[j,d,a,b]}')
        if g and (not d or d>hoje): erros.append(f'resultado sem data ou com data futura: {[j,d,a,b,g]}')
    if len({(q[2],q[3]) for q in f['jogos']})!=len(f['jogos']): erros.append('jogos repetidos na segunda fase: '+k)
    for j in {q[0] for q in f['jogos']}:
        L=[t for q in f['jogos'] if q[0]==j for t in q[2:4]]
        if len(set(L))!=len(L): erros.append(f'{k}: equipa repetida na {j}.ª jornada')
if erros: print('ERRO:','\n'.join(erros));sys.exit(1)
def tabela(f):
    T={t:dict(t=K(t),j=0,v=0,e=0,d=0,gm=0,gs=0,pts=0) for t in f['equipas']}
    for _,_,a,b,g in f['jogos']:
        if not g: continue
        for t,(m,s) in((a,g),(b,g[::-1])):
            x=T[t];x['j']+=1;x['v']+=m>s;x['e']+=m==s;x['d']+=m<s;x['gm']+=m;x['gs']+=s;x['pts']+=3*(m>s)+(m==s)
    return sorted(T.values(),key=lambda x:(-x['pts'],x['gs']-x['gm'],-x['gm']))
jogo=lambda q:dict(j=q[0],data=q[1],casa=K(q[2]),fora=K(q[3]),golos=q[4])
TB={k:tabela(f) for k,f in FA.items()}
for S in B['series']:
    L=[t for t,_,_ in S['equipas']];J={}
    for i,l in enumerate(B['matriz'].split('|')):
        for p in l.split():
            a,b=[L[int(x)-1] for x in p.split('-')];J[(a,b)]=dict(j=i+1,data=B['datas'][i],golos=None,des=None);J[(b,a)]=dict(j=i+10,data=B['datas'][i+9],golos=None,des=None)
    if len(J)!=90: erros.append('calendário incompleto '+S['serie'])
    for r in S['resultados']:
        x=J.get((r['casa'],r['fora']))
        if not x or x['j']!=r['j']: erros.append(f'jogo fora do calendário: {r}');continue
        x['golos']=r['golos'];x['data']=r['data'] or x['data'];x['des']=r.get('desfecho')
    tab=S['tabela'];n=len(tab)
    if sorted(x['t'] for x in tab)!=sorted(L): erros.append('equipas da tabela '+S['serie'])
    if sum(x['v'] for x in tab)!=sum(x['d'] for x in tab) or sum(x['gm'] for x in tab)!=sum(x['gs'] for x in tab): erros.append('somas da tabela '+S['serie'])
    if [x['pts'] for x in tab]!=sorted((x['pts'] for x in tab),reverse=True): erros.append('ordem da tabela '+S['serie'])
    if {x['t'] for x in tab[:5]}!={t for t in L if fase[t]=='campeao'}: erros.append('os cinco primeiros não são os do apuramento de campeão: '+S['serie'])
    AT={x['t']:1+sum(y['gm']>x['gm'] for y in tab) for x in tab};DF={x['t']:1+sum(y['gs']<x['gs'] for y in tab) for x in tab};EQ={}
    for pos,x in enumerate(tab,1):
        t=x['t'];res=[]
        if x['v']+x['e']+x['d']!=18 or x['j']!=18 or 3*x['v']+x['e']!=x['pts']: erros.append(f'linha da tabela: {x}')
        for (a,b),q in J.items():
            if t not in(a,b): continue
            c=a==t;g=q['golos'];o=g and(g if c else g[::-1]);r=('V' if o[0]>o[1] else 'E' if o[0]==o[1] else 'D') if o else q['des'] and(q['des'] if c else {'V':'D','D':'V','E':'E'}[q['des']])
            res.append(dict(j=q['j'],data=q['data'],casa=c,adv=K(b if c else a),golos=g,r=r,o=o))
        res.sort(key=lambda q:q['j']);con=[q for q in res if q['golos']];ps=lambda Q:sum(3*(q['r']=='V')+(q['r']=='E') for q in Q);certo=all(q['r'] for q in res)
        som=[sum(q['o'][0] for q in con),sum(q['o'][1] for q in con)];ved=[sum(q['r']==k for q in res) for k in'VED']
        if (som!=[x['gm'],x['gs']]) if len(con)==18 else som[0]>x['gm'] or som[1]>x['gs']: erros.append(f"{t}: golos {som}, tabela {x['gm']}-{x['gs']}")
        if (ved!=[x['v'],x['e'],x['d']]) if certo else any(p>q for p,q in zip(ved,(x['v'],x['e'],x['d']))): erros.append(f'{t}: V-E-D {ved}')
        P,W=[],[]
        if AT[t]<=3: P.append(f"Ataque: {x['gm']} golos em 18 jogos.")
        if DF[t]<=3: P.append(f"Defesa: só {x['gs']} golos sofridos em 18 jogos.")
        if AT[t]>=n-2: W.append(f"Pouco golo: {x['gm']} marcados em 18 jogos.")
        if DF[t]>=n-2: W.append(f"Defesa exposta: {x['gs']} golos sofridos em 18 jogos.")
        if x['v']>=11: P.append(f"Ganha com regularidade: {x['v']} vitórias em 18 jogos.")
        if x['d']<=3: P.append(f"Difícil de bater: {pl(x['d'],'derrota','derrotas')} em 18 jogos.")
        if x['e']>=6: W.append(f"Muitos empates: {x['e']} em 18 jogos.")
        if x['d']>=9: W.append(f"{x['d']} derrotas em 18 jogos.")
        if certo:
            for k,nm in((True,'em casa'),(False,'fora')):
                p=ps([z for z in res if z['casa']==k])
                if p>=19: P.append(f"Forte {nm}: {p} pontos em 9 jogos.")
                elif p<=6: W.append(f"Fraco {nm}: {pl(p,'ponto','pontos')} em 9 jogos.")
        if len(con)==18:
            z=sum(q['o'][1]==0 for q in res);b=sum(q['o'][0]==0 for q in res)
            if z>=7: P.append(f"{z} jogos sem sofrer golos.")
            if b>=7: W.append(f"Ficou em branco em {b} jogos.")
        u=res[-5:]
        if all(q['r'] for q in u):
            p=ps(u);txt=f"Últimos cinco jogos: {pl(p,'ponto','pontos')}"+(f", golos {sum(q['o'][0] for q in u)}–{sum(q['o'][1] for q in u)}." if all(q['o'] for q in u) else '.')
            (P if p>=10 else W if p<=4 else []).append(txt)
        for q in res: q.pop('o')
        k=fase[t];mj=[q for q in FA[k]['jogos'] if t in q[2:4]]
        f3=dict(fase=k,serie=None,adv=[K(a) for a in FA[k]['equipas'] if a!=t],jogos=[jogo(q) for q in mj])
        if any(q[4] for q in mj): f3['reg']=next(dict(y,pos=i) for i,y in enumerate(TB[k],1) if y['t']==K(t))
        EQ[K(t)]=dict(sig=t,emblema=tem(t),nome=nomes[t][0],curto=nomes[t][1],cor='#0c3f48',cor2='#ffc53d',pos=pos,reg={c:x[c] for c in('j','v','e','d','gm','gs','pts')},agora=None,forma=[q['r'] for q in u] if all(q['r'] for q in u) else [],fortes=P[:5],vigiar=W[:5],res=res,conhecidos=len(con),proximos=[],f3=f3,tecnica=[dict(nome=a,funcao=f) for a,f in B['tecnica'].get(t,{}).get('l',[])],**({'kit':KIT[t]} if t in KIT else eqj('sub17',t)))
    con=[dict(j=q['j'],data=q['data'],casa=K(a),fora=K(b),golos=q['golos']) for (a,b),q in J.items() if q['golos']];sm=90-len(con);ded=sum(bool(r.get('deduzido')) for r in S['resultados'])
    out.append(dict(id=S['id'],f3='s17f',simples=True,fim=True,prova=f"Nacional Sub-17, I\u00a0Divisão, Série\u00a0{S['serie']}",curto=f"Sub-17 {S['serie']}",assoc='FPF',escalao='Sub-17',jornada=18,apuram=5,
      zona='A linha separa os cinco primeiros, que seguem para o apuramento de campeão, dos cinco que jogam a manutenção.',
      aviso='Primeira fase concluída. '+(f"Conhecem-se {len(con)} dos 90 resultados; "+('do outro' if sm==1 else f'dos outros {sm}')+' sabe-se quem ganhou ou se houve empate, mas falta o marcador.' if sm else 'Todos os 90 resultados são conhecidos.')+(f' {ded} foram deduzidos das tabelas publicadas, sem notícia direta.' if ded else ''),
      ordem=[K(x['t']) for x in tab],equipas=EQ,jogos={},ultimos=sorted((q for q in con if q['j']>=17),key=lambda q:-q['j']),proxima=[],marcadores=[]))
    print(S['serie'],len(con),'de 90 resultados')
erros+=[f'equipa técnica de equipa desconhecida: {t}' for t in B['tecnica'] if t not in nomes]
if erros: print('ERRO:','\n'.join(erros));sys.exit(1)
f=lambda k:dict(texto=FA[k]['texto'],inicio=FA[k]['inicio'],tabela=TB[k],jogos=[jogo(q) for q in FA[k]['jogos']])
fase3=dict(id='s17f',escalao='Sub-17',nome='2.ª fase',curto='Sub-17 2.ª fase',titulo='Nacional Sub-17, I\u00a0Divisão: 2.ª\u00a0fase',lead='Dez equipas vão ao apuramento de campeão e dez à manutenção.',resumo='Apuramento de campeão e manutenção, a partir de 9 de janeiro',
  eq={K(t):dict(nome=n,curto=c,sig=t,emblema=tem(t),serie=onde[t]) for t,(n,c) in nomes.items()},campeao=f('campeao'),manutencao=dict(f('manut'),equipas=[K(t) for t in FA['manut']['equipas']],series=[dict(nome='',tabela=TB['manut'])]))
json.dump(dict(atualizado=hoje,provas=out,fase3=fase3),open(os.path.join(R,'sub17.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print('escrito')
