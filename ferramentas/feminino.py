# Constrói feminino.json (futebol feminino sénior) a partir de base/feminino.json. Mesma lógica de nacional.py.
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');B=json.load(open(os.path.join(R,'base/feminino.json'),encoding='utf-8'))
JG=json.load(open(os.path.join(R,'base/jogadores_fem.json'),encoding='utf-8'))   # plantéis e marcadores: ver INSTRUCOES.md
QP=json.load(open(os.path.join(R,'base/equipamentos_fem.json'),encoding='utf-8'))   # equipamentos por sigla
hoje=sys.argv[1] if len(sys.argv)>1 else B['atualizado'];erros=[];avisos=[];out=[];K=lambda t:'FEM-'+t
pl=lambda n,a,b:f"{n} {a if n==1 else b}"
F2=B.get('fase3') or {}   # 2.ª fase da IV Divisão: Séries Norte e Sul
def f2tab(k):
    P=F2[k];T={t:dict(t=K(t),j=0,v=0,e=0,d=0,gm=0,gs=0,pts=0) for t in P['equipas']}
    for d,a,b,g,j in P['jogos']:
        if a not in T or b not in T or a==b: erros.append(f'2.ª fase: jogo fora da Série {k}: {a}-{b}');continue
        if not g: continue
        if d>hoje: erros.append(f'2.ª fase: resultado com data futura {a}-{b}')
        for t,(m,s) in((a,g),(b,g[::-1])):
            x=T[t];x['j']+=1;x['v']+=m>s;x['e']+=m==s;x['d']+=m<s;x['gm']+=m;x['gs']+=s;x['pts']+=3*(m>s)+(m==s)
    if len({(q[1],q[2]) for q in P['jogos']})!=len(P['jogos']): erros.append(f'2.ª fase: jogo repetido na Série {k}')
    return sorted(T.values(),key=lambda x:(-x['pts'],x['gs']-x['gm'],-x['gm']))
f2jogo=lambda q:dict(data=q[0],casa=K(q[1]),fora=K(q[2]),golos=q[3],j=q[4])
def f3de(t,S):
    k=next((k for k in('norte','sul') if S.get('f3') and t in F2[k]['equipas']),None)
    if not k: return {}
    r=next(dict(y,pos=i) for i,y in enumerate(f2tab(k),1) if y['t']==K(t));f=dict(fase='campeao' if k=='norte' else 'manut',serie=None,adv=[K(a) for a in F2[k]['equipas'] if a!=t],jogos=[f2jogo(q) for q in sorted(F2[k]['jogos'],key=lambda q:q[0] or '9') if t in q[1:3]])
    if r['j']: f['reg']=r
    return dict(f3=f)
for S in B['series']:
    I=S;L=[e['t'] for e in S['equipas']];n=len(L);V=n-1;UMA=S.get('volta')==1;NJ=len(S['datas']);DT=S['datas'];J={};er=lambda m:erros.append(f"{S['id']}: {m}")
    for r in S['resultados']:
        k=(r['casa'],r['fora'])
        if k in J: er(f'jogo repetido {k}')
        if r['data']>hoje: er(f'resultado com data futura {k}')
        if len(r['golos'])!=2: er(f'resultado incompleto {k}')
        J[k]=dict(j=r['j'],data=r['data'],golos=r['golos'],hora=None)
    for r in S['marcados']:
        k=(r['casa'],r['fora'])
        if k not in J: J[k]=dict(j=r['j'],data=r['data'],golos=None,hora=r['hora'])
    # segunda volta: a mesma jornada mais V, com a casa trocada
    for (a,b),q in [] if UMA else list(J.items()):
        if (b,a) not in J: j=q['j']+V if q['j']<=V else q['j']-V;J[(b,a)]=dict(j=j,data=DT[j-1],golos=None,hora=None)
    if UMA:   # uma só volta (IV Divisão): cada par joga uma vez; com equipas ímpares há folgas
        if len(J)!=n*V//2 or len({frozenset(k) for k in J})!=len(J): er(f'uma volta: {len(J)} de {n*V//2} jogos')
    elif set(J)!={(a,b) for a in L for b in L if a!=b}: er(f"calendário incompleto: {len(J)} de {n*V} jogos; faltam {sorted({(a,b) for a in L for b in L if a!=b}-set(J))[:6]}")
    for j in range(1,(NJ if UMA else 2*V)+1):
        w=[t for k,q in J.items() if q['j']==j for t in k]
        if (len(set(w))!=len(w) or len(w)<n-n%2) if UMA else sorted(w)!=sorted(L): er(f'jornada {j} não tem cada equipa uma vez')
    if sorted(S['ordem'])!=sorted(L): er('ordem')
    N=max([j for j in range(1,(NJ if UMA else 2*V)+1) if sum(q['j']==j and bool(q['golos']) for q in J.values())>n/4],default=0)
    G={}
    for t in L:
        l=[]
        for (a,b),q in J.items():
            if t in(a,b):
                c=a==t;g=q['golos'];r=None
                if g: m,s=g if c else g[::-1];r='V' if m>s else 'E' if m==s else 'D'
                l.append(dict(j=q['j'],data=q['data'],casa=c,adv=b if c else a,golos=g,r=r,hora=q['hora'],**(dict(m=m,s=s) if g else {})))
        G[t]=l
    def reg(Q):
        v,e,d=[sum(q['r']==x for q in Q) for x in'VED'];return dict(j=len(Q),v=v,e=e,d=d,gm=sum(q['m'] for q in Q),gs=sum(q['s'] for q in Q),pts=3*v+e)
    T={t:reg([q for q in G[t] if q['golos']]) for t in L}
    ordem=sorted(L,key=lambda t:(-T[t]['pts'],S['ordem'].index(t)))   # empates: ordem publicada
    of=S.get('oficial') or {}
    for t,p in of.items():
        if T[t]['pts']!=p: er(f"{t}: {T[t]['pts']} pontos calculados, {p} publicados")
        if S.get('golos') and [T[t]['gm'],T[t]['gs']]!=S['golos'][t]: er(f"{t}: golos {T[t]['gm']}-{T[t]['gs']}, publicados {S['golos'][t]}")
    pos={t:i+1 for i,t in enumerate(ordem)};rk=lambda f:{t:1+sum(f(T[u])<f(T[t]) for u in L) for t in L}
    tp,fu=(3,n-2) if n>=8 else (2,n-1)   # séries pequenas: só os dois primeiros e os dois últimos contam como extremos
    AT,DF=rk(lambda x:-x['gm']/max(1,x['j'])),rk(lambda x:x['gs']/max(1,x['j']));EQ={};info={e['t']:e for e in S['equipas']}
    for t in L:
        x=T[t];f=sorted((q for q in G[t] if q['golos']),key=lambda q:(q['data'],q['j']));ad=[q for q in G[t] if not q['golos'] and (not q['data'] or q['data']<=hoje)]
        px=sorted((q for q in G[t] if not q['golos'] and q['data'] and q['data']>hoje),key=lambda q:(q['data'],q['j']));u=f[-5:];U=reg(u);C,O=reg([q for q in f if q['casa']]),reg([q for q in f if not q['casa']])
        z=sum(q['s']==0 for q in f);br=sum(q['m']==0 for q in f);top=reg([q for q in f if pos[q['adv']]<=4]);um=sum(q['r']=='V' and q['m']-q['s']==1 for q in f)
        def seq(ok):
            k=0
            for q in reversed(f):
                if not ok(q): break
                k+=1
            return k
        P,W=[],[]
        if AT[t]<=tp: P.append(f"{AT[t]}.º ataque da prova: {x['gm']} golos em {x['j']} jogos.")
        if DF[t]<=tp: P.append(f"{DF[t]}.ª defesa da prova: só {x['gs']} golos sofridos.")
        if z>=x['j']*.4: P.append(f"Não sofreu golos em {z} dos {x['j']} jogos.")
        s=seq(lambda q:q['r']!='D');w=seq(lambda q:q['r']=='V')
        if w>=3: P.append(f"Vem de {w} vitórias seguidas.")
        elif s>=5: P.append(f"Não perde há {s} jogos.")
        if C['j']>3 and C['pts']/C['j']>=2.2: P.append(f"Forte em casa: {C['pts']} pontos em {C['j']} jogos.")
        if O['j']>3 and O['pts']/O['j']>=1.8: P.append(f"Pontua fora: {O['pts']} pontos em {O['j']} jogos.")
        if top['j']>2 and top['pts']/top['j']>=1.8: P.append(f"Responde aos do topo: {top['pts']} pontos em {top['j']} jogos com o atual top 4.")
        if U['pts']>=10: P.append(f"Bom momento: {U['pts']} pontos nos últimos cinco jogos.")
        if x['e']>=5 and x['d']<=2: P.append(f"Difícil de bater: {pl(x['d'],'derrota','derrotas')} em {x['j']} jogos.")
        if AT[t]>=fu: W.append(f"Pouco golo: {x['gm']} marcados em {x['j']} jogos.")
        if DF[t]>=fu: W.append(f"Defesa exposta: {x['gs']} golos sofridos em {x['j']} jogos.")
        if br>=x['j']*.35: W.append(f"Ficou em branco em {br} dos {x['j']} jogos.")
        s=seq(lambda q:q['r']!='V');w=seq(lambda q:q['r']=='D')
        if w>=3: W.append(f"Vem de {w} derrotas seguidas.")
        elif s>=4: W.append(f"Não ganha há {s} jogos.")
        if C['j']>3 and C['pts']/C['j']<1.1: W.append(f"Fraca em casa: {pl(C['pts'],'ponto','pontos')} em {C['j']} jogos.")
        if O['j']>3 and O['pts']/O['j']<.8: W.append(f"Sofre fora: {pl(O['pts'],'ponto','pontos')} em {O['j']} jogos.")
        if top['j']>2 and top['pts']/top['j']<.7: W.append(f"Custa-lhe o topo: {pl(top['pts'],'ponto','pontos')} em {top['j']} jogos com o atual top 4.")
        if U['pts']<=4 and s<4: W.append(f"Momento fraco: {pl(U['pts'],'ponto','pontos')} nos últimos cinco jogos.")
        if um>=4 and um>=x['v']*.6: W.append(f"Margens curtas: {um} das {x['v']} vitórias foram por um golo.")
        if x['e']>=x['j']*.45: W.append(f"Muitos empates: {x['e']} em {x['j']} jogos.")
        mk=JG['marcadores'].get(t,[]);go=JG['plantel'].get(t,{}).get('golos_omitidos',0);sg=sum(m[1] for m in mk)+go
        if sg>x['gm']: avisos.append(f"{t}: a lista de marcadores soma {sg} golos, a tabela {x['gm']}")
        if mk and (len(mk)<2 or mk[0][1]>mk[1][1]) and x['gm']>=9 and mk[0][1]>=x['gm']*.4: W.insert(0,f"Depende de {mk[0][0]}: {mk[0][1]} dos {x['gm']} golos.")
        elif x['gm']>=15 and len(mk)>=9: P.append(f"Golos repartidos por {len(mk)} jogadoras.")
        pq=JG['plantel'].get(t,{});CA='nome num setor j min g am vm'.split()
        # distância às linhas da tabela
        pt=lambda v:pl(v,'ponto','pontos');A=I['apuram'];q=lambda i:T[ordem[i-1]]['pts'];i=pos[t];d=[];Z=I['topo'];PO=I.get('play') or []
        if i<=A: a=x['pts']-q(A+1);d.append(f"Está na {Z}, "+(f"com {pt(a)} de avanço sobre o {A+1}.º." if a else f"com os mesmos pontos do {A+1}.º."))
        else: a=q(A)-x['pts'];d.append(f"Está a {pt(a)} da {Z}." if a else f"Tem os mesmos pontos do {A}.º, o último lugar da {Z}.")
        if PO and A<i<PO[0]: a=x['pts']-q(PO[0]);d.append(f"Tem {pt(a)} de avanço sobre o play-off de manutenção." if a else f"Tem os mesmos pontos do {PO[0]}.º, o primeiro lugar do play-off de manutenção.")
        elif PO and i>=PO[0]: a=q(PO[0]-1)-x['pts'];d.append(f"Está na zona de {'play-off de manutenção' if i in PO else 'descida'}, a {pt(a)} do {PO[0]-1}.º lugar.")
        if S.get('f3'):   # primeira fase terminada: a 2.ª fase diz quem passou
            sf=next((k for k in('norte','sul') if t in F2[k]['equipas']),None)
            d=[f"Passou à 2.ª fase, na Série {sf.capitalize()}, com o {i}.º lugar."] if sf else [f"Ficou em {i}.º e não passou à 2.ª fase."]
        lim=lambda q:{k:(K(v) if k=='adv' else v) for k,v in q.items() if k not in('m','s') and not(k=='hora')}
        nota=[]
        for q_ in ad: nota.append(f"Tem em atraso o jogo da {q_['j']}.ª jornada com {info[q_['adv']]['curto']} ({'casa' if q_['casa'] else 'fora'}), "+('com data por marcar.' if not q_['data'] else 'sem resultado conhecido.'))
        if B['notas'].get(t): nota.append(B['notas'][t])
        em=os.path.exists(os.path.join(R,'emblemas',K(t)+'.png'))
        if not em: avisos.append(f'{t}: sem emblema, a página mostra a sigla')
        EQ[K(t)]=dict(sig=t,emblema=em,**{k:info[t][k] for k in('nome','curto','cor','cor2')},pos=i,reg=x,agora=None,casa=C,fora=O,zeros=z,branco=br,ratq=AT[t],rdef=DF[t],top4=top,u5=U,distancia=' '.join(d),forma=[q['r'] for q in u],fortes=P[:6],vigiar=W[:6],nota=' '.join(nota),
          res=[lim(q) for q in f],conhecidos=len(f),plantel=[dict(zip(CA,z)) for z in sorted(pq.get('j',[]),key=lambda z:-(z[4] or 0))],plantel_fonte=pq.get('fonte',''),parcial=bool(pq.get('parcial')),marcadores=mk,golos_omitidos=go,omitidos=JG['plantel'].get(t,{}).get('omitidos',0),sem_autor=x['gm']-sg,proximos=[dict(lim(q),hora=q['hora']) for q in px[:3]],tecnica=[dict(nome=a,funcao=b) for a,b in B['tecnica'].get(t,[])],**(QP.get(t) or dict(equipamentos=[],marca='',equip_nota='')),**f3de(t,S))
    jog=[dict(j=q['j'],data=q['data'],casa=K(a),fora=K(b),golos=q['golos'],hora=q['hora']) for (a,b),q in J.items()]
    rec=sorted((q for q in jog if q['j']==N and q['golos']),key=lambda q:q['data']);nx=[q for q in jog if q['j']==N+1];px=sorted((q for q in nx if not q['golos'] and q['data']),key=lambda q:(q['data'],q['hora'] or ''))
    C_=lambda k:EQ[k]['curto'];av=[S['aviso']] if S.get('aviso') else []
    for q in jog:
        if not q['golos'] and (not q['data'] or q['data']<=hoje): av.append(f"Em atraso: {C_(q['casa'])}–{C_(q['fora'])}, da {q['j']}.ª jornada"+(', sem data marcada.' if not q['data'] else ', sem resultado conhecido.'))
        if q['golos'] and q['j']>N: av.append(f"Já jogado: {C_(q['casa'])} {q['golos'][0]}–{q['golos'][1]} {C_(q['fora'])}, da {q['j']}.ª jornada.")
    if sum(x['gm'] for x in T.values())!=sum(x['gs'] for x in T.values()): er('golos')
    out.append(dict(id=S['id'],simples=True,nac=True,fem=True,fase=bool(S.get('fase')),nivel=S['nivel'],prova=S['nome'],curto=S['curto'],assoc='FPF',escalao='Seniores',jornada=N,apuram=I['apuram'],linhas=I['linhas'],zona=I['zona'],aviso=' '.join(av),**({'fim':True} if S.get('fim') else {}),**({'f3':S['f3']} if S.get('f3') else {}),
      ordem=[K(t) for t in ordem],equipas=EQ,jogos={},ultimos=rec,proxima=px,data_jog=JG['data'],marcadores=sorted(([m[0],K(t),m[1]] for t in L for m in JG['marcadores'].get(t,[])),key=lambda m:-m[2])[:20]))
    print(S['id'],f"{sum(bool(q['golos']) for q in jog)} jogos, {N}.ª jornada",[(t,T[t]['pts']) for t in ordem][:3],'sem treinador:',[t for t in L if not any(f.startswith('Treinador') and 'adj' not in f and 'guarda' not in f for _,f in B['tecnica'].get(t,[]))])
des=set(B['tecnica'])|set(B['notas']);des-={e['t'] for S in B['series'] for e in S['equipas']}
if des: erros.append(f'siglas desconhecidas {des}')
if avisos: print('AVISO:','\n'.join(avisos))
if erros: print('ERRO:','\n'.join(erros));sys.exit(1)
x={}
if F2:
    eq={k:dict(nome=e['nome'],curto=e['curto'],sig=e['sig'],emblema=e['emblema'],serie=p['id'][-1].upper()) for p in out if p.get('f3') for k,e in p['equipas'].items() if e.get('f3')}
    bl=lambda k:dict(texto=F2[k]['texto'],inicio='2026-12-20',jogos=[f2jogo(q) for q in F2[k]['jogos']])
    x=dict(fase3=dict(id=F2['id'],fem=True,nivel=F2['nivel'],escalao='Seniores femininos',nome='2.ª fase',curto='IV Divisão, 2.ª fase',titulo='IV\u00a0Divisão feminina: 2.ª\u00a0fase',lead='Os nove vencedores das séries e os sete melhores segundos, em duas séries de oito.',tc='Série Norte',tm='Série Sul',resumo='Séries Norte e Sul, 16 equipas',eq=eq,campeao=dict(bl('norte'),tabela=f2tab('norte')),manutencao=dict(bl('sul'),equipas=[K(t) for t in F2['sul']['equipas']],series=[dict(nome='',tabela=f2tab('sul'))])))
if erros: print('ERRO:','\n'.join(erros));sys.exit(1)
json.dump(dict(atualizado=hoje,provas=out,**x),open(os.path.join(R,'feminino.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print('escrito')
