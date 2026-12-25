# Constrói sub15.json (Nacional Sub-15, I Divisão) a partir de base/sub15.json. Sem nomes de jogadores, por serem menores.
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');B=json.load(open(os.path.join(R,'base/sub15.json'),encoding='utf-8'))
hoje=sys.argv[1] if len(sys.argv)>1 else B['atualizado'];N=B['tabela_apos'];erros=[]
pl=lambda n,a,b:f"{n} {a if n==1 else b}"
from equip_jovens import eqj
KIT=dict(BRA='NAC-BRB',VSC='NAC-VSB',PAC='NAC-PAC',BEL='NAC-BEL',ALV='NAC-ALB',VFC='NAC-VFC') # equipamentos do mesmo clube, já na plataforma
out=[]
for S in B['series']:
    L=[t for t,_,_ in S['equipas']];K=lambda t:'S15-'+t;J={}
    for i,l in enumerate(B['matriz'].split('|')):
        for p in l.split():
            a,b=[L[int(x)-1] for x in p.split('-')]
            J[(a,b)]=dict(j=i+1,data=B['datas'][i],golos=None);J[(b,a)]=dict(j=i+10,data=B['datas'][i+9],golos=None)
    if len(J)!=90: erros.append('calendário incompleto '+S['serie'])
    for r in S['resultados']:
        x=J.get((r['casa'],r['fora']))
        if not x or x['j']!=r['j']: erros.append(f"jogo fora do calendário: {r}");continue
        x['golos']=r['golos'];x['data']=r['data'] or x['data']
        if r['golos'] and x['data']>hoje: erros.append(f'resultado com data futura: {r}')
    tab=S['tabela'];T={x['t']:x for x in tab}
    if sum(x['v'] for x in tab)!=sum(x['d'] for x in tab): erros.append('vitórias != derrotas '+S['serie'])
    if sorted(T)!=sorted(L): erros.append('equipas da tabela '+S['serie'])
    g=[x for x in tab if x['gm'] is not None]
    if len(g)==len(tab) and sum(x['gm'] for x in g)!=sum(x['gs'] for x in g): erros.append('golos marcados != sofridos '+S['serie'])
    rk=lambda f:{x['t']:1+sum(f(y)<f(x) for y in g) for x in g}
    AT,DF=rk(lambda x:-x['gm']/x['j']),rk(lambda x:x['gs']/x['j']);agora={t:(j,p) for t,j,p in S['agora']};EQ={}
    for pos,x in enumerate(tab,1):
        t=x['t'];assert x['v']+x['e']+x['d']==x['j'] and 3*x['v']+x['e']==x['pts'],x
        res=[]
        for (a,b),q in J.items():
            if t not in(a,b): continue
            c=a==t;G=q['golos'];r=None
            if G: m,s=(G if c else G[::-1]);r='V' if m>s else 'E' if m==s else 'D'
            res.append(dict(j=q['j'],data=q['data'],casa=c,adv=K(b if c else a),golos=G,r=r))
        res.sort(key=lambda q:(q['data'],q['j']));feitos=[q for q in res if q['data']<=hoje];px=[q for q in res if q['data']>hoje];con=[q for q in feitos if q['golos']]
        som=lambda Q:(sum(q['golos'][0 if q['casa'] else 1] for q in Q),sum(q['golos'][1 if q['casa'] else 0] for q in Q),sum(3*(q['r']=='V')+(q['r']=='E') for q in Q))
        # época completa conhecida jogo a jogo: tem de bater com a tabela publicada e com os pontos publicados depois
        velho=[q for q in con if q['j']<=N and q['data']<B['tabela_data']]
        if x['gm'] is not None and len(velho)==x['j'] and som(velho)!=(x['gm'],x['gs'],x['pts']): erros.append(f"{t}: {som(velho)} != tabela")
        nov=[q for q in feitos if q['data']>=B['tabela_data'] or q['j']>N]
        ag=None
        # todos os resultados desde a tabela conhecidos: os pontos atuais calculam-se
        if t not in agora and x['gm'] is not None and nov and all(q['golos'] for q in nov) and x['j']+len(nov)==len(feitos): agora[t]=(len(feitos),x['pts']+som(nov)[2])
        if t in agora:
            j,p=agora[t];ag=dict(j=j,pts=p)
            kn=[q for q in nov if q['golos']]
            if x['j']+len(kn)==j:
                a,b,c=som(kn)
                if x['pts']+c!=p: erros.append(f"{t}: {x['pts']+c} pontos calculados, {p} publicados")
                ag|=dict(gm=x['gm']+a,gs=x['gs']+b,v=x['v']+sum(q['r']=='V' for q in kn),e=x['e']+sum(q['r']=='E' for q in kn),d=x['d']+sum(q['r']=='D' for q in kn))
        F,W=[],[]
        if t in AT:
            if AT[t]<=3: F.append(f"Ataque: {x['gm']} golos em {x['j']} jogos.")
            if DF[t]<=3: F.append(f"Defesa: só {x['gs']} golos sofridos em {x['j']} jogos.")
            if AT[t]>=len(g)-2: W.append(f"Pouco golo: {x['gm']} marcados em {x['j']} jogos.")
            if DF[t]>=len(g)-2: W.append(f"Defesa exposta: {x['gs']} golos sofridos em {x['j']} jogos.")
        if x['v']/x['j']>=.6: F.append(f"Ganha com regularidade: {x['v']} vitórias em {x['j']} jogos.")
        if x['d']<=2: F.append(f"Difícil de bater: {pl(x['d'],'derrota','derrotas')} em {x['j']} jogos.")
        if x['e']>=4: W.append(f"Muitos empates: {x['e']} em {x['j']} jogos.")
        if x['d']/x['j']>=.5: W.append(f"{x['d']} derrotas em {x['j']} jogos.")
        if x['v']==0: W.append('Ainda sem vitórias nesse período.')
        # leituras só com séries completas de resultados conhecidos
        u=feitos[-5:]
        if len(u)==5 and all(q['golos'] for q in u):
            a,b,c=som(u);txt=f"Últimos cinco jogos: {pl(c,'ponto','pontos')}, golos {a}–{b}."
            (F if c>=10 else W if c<=4 else []).append(txt)
        EQ[K(t)]=dict(sig=t,emblema=os.path.exists(os.path.join(R,'emblemas',K(t)+'.png')),nome=next(n for a,n,_ in S['equipas'] if a==t),curto=next(n for a,_,n in S['equipas'] if a==t),cor='#0c3f48',cor2='#ffc53d',pos=pos,reg={k:x[k] for k in('j','v','e','d','gm','gs','pts')},agora=ag,forma=[q['r'] for q in u] if all(q['golos'] for q in u) else [],fortes=F[:5],vigiar=W[:5],res=feitos,conhecidos=len(con),proximos=px[:3],tecnica=[dict(nome=n,funcao=f) for n,f in B['tecnica'].get(t,{}).get('l',[])],**({'kit':KIT[t]} if t in KIT else eqj('sub15',t)))
    jog=[dict(j=q['j'],data=q['data'],casa=K(a),fora=K(b),golos=q['golos']) for (a,b),q in J.items()]
    fut=sorted((q for q in jog if q['data']>hoje),key=lambda q:(q['j'],q['data']));con=sorted((q for q in jog if q['golos']),key=lambda q:(q['data'],q['j']))
    feit=[q for q in jog if q['data']<=hoje]
    out.append(dict(id=S['id'],simples=True,prova=f"Nacional Sub-15, I\u00a0Divisão, Série\u00a0{S['serie']}",curto=f"Sub-15 {S['serie']}",assoc='FPF',escalao='Sub-15',jornada=N,apuram=5,
      zona='A linha separa os cinco primeiros, que em 2025/26 seguiram para o apuramento de campeão. O regulamento de 2026/27 está por confirmar.',
      aviso=f"Classificação após a {N}.ª jornada. "+(f"Todos os {len(feit)} resultados até agora são conhecidos." if len(con)==len(feit) else f"Conhecemos {len(con)} dos {len(feit)} resultados até agora; os outros aparecem como “por confirmar”."),
      ordem=[K(x['t']) for x in tab],equipas=EQ,jogos={},ultimos=con[-12:][::-1],proxima=[q for q in fut if fut and q['j']==fut[0]['j']],marcadores=[]))
    print(S['serie'],len(con),'de',len(feit),'resultados')
erros+=[f'equipa técnica de equipa desconhecida: {t}' for t in B['tecnica'] if not any(t==q[0] for S in B['series'] for q in S['equipas'])]
if erros: print('ERRO:','\n'.join(erros));sys.exit(1)
json.dump(dict(atualizado=hoje,provas=out),open(os.path.join(R,'sub15.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print('escrito')
