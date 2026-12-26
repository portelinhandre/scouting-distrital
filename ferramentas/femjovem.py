# Constrói femjovem.json (escalões de formação femininos da FPF) a partir de base/femjovem.json. Sem nomes de jogadoras, por serem menores.
# Um jogo já passado sem "golos" fica por confirmar; "des" guarda só o desfecho para a equipa da casa. Com "tabela", usa os lugares e números publicados em vez de os calcular.
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');B=json.load(open(os.path.join(R,'base/femjovem.json'),encoding='utf-8'))
hoje=sys.argv[1] if len(sys.argv)>1 else B['atualizado'];erros=[];out=[];pl=lambda n,a,b:f"{n} {a if n==1 else b}"
FE=json.load(open(os.path.join(R,'feminino.json'),encoding='utf-8'));KIT={t[4:]:e.get('kit') or t for p in FE['provas'] for t,e in p['equipas'].items() if e.get('kit') or e.get('equipamentos')};QF=json.load(open(os.path.join(R,'base/equipamentos_fem.json'),encoding='utf-8'))
def tab(eqs,G):
    T={t:dict(t=t,j=0,v=0,e=0,d=0,gm=0,gs=0,pts=0) for t in eqs}
    for a,b,r in G:
        for t,(m,s) in((a,r),(b,r[::-1])):
            x=T[t];x['j']+=1;x['v']+=m>s;x['e']+=m==s;x['d']+=m<s;x['gm']+=m;x['gs']+=s;x['pts']+=3*(m>s)+(m==s)
    def cd(x):
        E={y['t'] for y in T.values() if y['pts']==x['pts']};o=[r if a==x['t'] else r[::-1] for a,b,r in G if a in E and b in E and x['t'] in(a,b)]
        return (-sum(3*(m>s)+(m==s) for m,s in o),sum(s-m for m,s in o))
    return sorted(T.values(),key=lambda x:(-x['pts'],*cd(x),x['gs']-x['gm'],-x['gm']))
def leitura(L,x,rk):
    V,W=[],[];q=x['j'];ps=lambda Z:sum(3*(z['r']=='V')+(z['r']=='E') for z in Z)
    if rk:
        a,d,n=rk
        if a<=3: V.append(f"Ataque: {x['gm']} golos em {q} jogos.")
        if d<=3: V.append(f"Defesa: só {x['gs']} golos sofridos em {q} jogos.")
        if a>=n-2: W.append(f"Pouco golo: {x['gm']} marcados em {q} jogos.")
        if d>=n-2: W.append(f"Defesa exposta: {x['gs']} golos sofridos em {q} jogos.")
    if x['v']>=.6*q: V.append(f"Ganha com regularidade: {pl(x['v'],'vitória','vitórias')} em {q} jogos.")
    if x['d']<=.2*q: V.append(f"Difícil de bater: {pl(x['d'],'derrota','derrotas') if x['d'] else 'sem derrotas'} em {q} jogos.")
    if x['e']>=.35*q: W.append(f"Muitos empates: {x['e']} em {q} jogos.")
    if x['d']>=.5*q: W.append(f"{x['d']} derrotas em {q} jogos.")
    C=[y for y in L if y['golos']]
    if len(C)==q:
        for k,c in((True,'em casa'),(False,'fora')):
            z=[y for y in C if y['casa']==k];p=ps(z)
            if len(z)>2 and p>=.6*3*len(z): V.append(f"Forte {c}: {pl(p,'ponto','pontos')} em {len(z)} jogos.")
            elif len(z)>2 and p<=.27*3*len(z): W.append(f"Fraco {c}: {pl(p,'ponto','pontos') if p else 'nenhum ponto'} em {len(z)} jogos.")
        m=lambda y:y['golos'] if y['casa'] else y['golos'][::-1]
        z=sum(m(y)[1]==0 for y in C);b=sum(m(y)[0]==0 for y in C)
        if z>=5: V.append(f"{z} jogos sem sofrer golos.")
        if b>=4: W.append(f"Ficou em branco em {b} jogos.")
        u=sorted(C,key=lambda y:(y['data'],y['j']))[-5:];p=ps(u);tx=f"Últimos cinco jogos: {pl(p,'ponto','pontos') if p else 'nenhum ponto'}, golos {sum(m(y)[0] for y in u)}–{sum(m(y)[1] for y in u)}."
        (V if p>=10 else W if p<=4 else []).append(tx)
    return V[:5],W[:5]
F=B['fase'];F2=B.get('fase2')
# Com "final", a tabela publicada é a do fim da fase: confere as contas da série. "emb" aponta para um emblema já existente (0 = só a sigla) e "kit" para a equipa sénior com equipamentos.
TX=dict(campeao='Os seis primeiros da 1.ª fase, a duas voltas, em 10 jornadas, de 9 de janeiro a 1 de maio. Só se conhece o calendário do FC Porto; o resto está por confirmar.',manutencao='Os seis últimos da 1.ª fase, a duas voltas. O calendário está quase todo por confirmar.')
for S in B['provas']:
    K=lambda t:S['k']+'-'+t;nm={t:x for t,*x in S['equipas']};G=S['jogos'];P=S.get('tabela');fi=S.get('final');n=len(nm);em={t:S.get('emb',{}).get(t,'FEM-'+t) for t in nm};H={t:[] for t in nm};X={t:[] for t in nm}
    erros+=[f'falta o emblema {em[t]}' for t in nm if em[t] and not os.path.exists(os.path.join(R,'emblemas',em[t]+'.png'))]
    erros+=[f'equipa técnica de equipa desconhecida: {t}' for t in S['tecnica'] if t not in nm]
    vis=set()
    for g in G:
        if g['casa'] not in nm or g['fora'] not in nm: erros.append(f'equipa desconhecida: {g}');continue
        if (g['casa'],g['fora']) in vis: erros.append(f'jogo repetido: {g}')
        vis.add((g['casa'],g['fora']));feito=bool(g['golos'] or g.get('des'))
        if feito and g['data'] and g['data']>hoje: erros.append(f'resultado com data futura: {g}')
        for t,a,c in((g['casa'],g['fora'],True),(g['fora'],g['casa'],False)):
            if g['data'] and g['data']>=hoje and not feito: X[t].append(dict(j=g['j'],data=g['data'],hora=g.get('hora'),casa=c,adv=K(a)));continue
            r=None
            if g['golos']: m,s=g['golos'] if c else g['golos'][::-1];r='V' if m>s else 'E' if m==s else 'D'
            elif g.get('des'): r=g['des'] if c else {'V':'D','D':'V','E':'E'}[g['des']]
            H[t].append(dict(j=g['j'],data=g['data'],casa=c,adv=K(a),golos=g['golos'],r=r,**(dict(ded=1) if g.get('ded') else {})))
    if not P:
        if len(G)!=n*(n-1)//2 or len({frozenset((g['casa'],g['fora'])) for g in G})!=len(G): erros.append('calendário incompleto '+S['id'])
        for j in range(1,S['jornadas']+1):
            if len({t for g in G if g['j']==j for t in(g['casa'],g['fora'])})!=n: erros.append(f"{S['id']}: equipas repetidas na {j}.ª jornada")
        T=tab(list(nm),[(g['casa'],g['fora'],g['golos']) for g in G if g['golos']]);REG={x['t']:x for x in T};LUG={x['t']:i for i,x in enumerate(T,1)};ordem=[x['t'] for x in T];jor=S['jornadas']
        if ordem[:6]!=F['campeao']: erros.append('os seis primeiros não são os apurados: '+' '.join(ordem))
    else:
        jor=P['jornada'];LUG={t:P['lugar'].get(t) for t in nm};REG={t:dict(P['reg'].get(t) or dict.fromkeys(('j','v','e','d','gm','gs','pts'))) for t in nm}
        sem=[t for t in nm if not LUG[t]];ordem=sorted((t for t in nm if LUG[t]),key=LUG.get);i=next((i for i,t in enumerate(ordem) if LUG[t]!=i+1),len(ordem));ordem[i:i]=sorted(sem,key=lambda t:nm[t][1])
        for t,x in P['reg'].items():
            C=[y for y in H[t] if y['r']]
            if x['pts']!=3*x['v']+x['e'] or x['j']!=x['v']+x['e']+x['d'] or any(sum(y['r']==r for y in C)>x[k] for r,k in(('V','v'),('E','e'),('D','d'))): erros.append(f'registo publicado não bate: {t}')
        if fi:
            Z=lambda k:sum(x[k] for x in REG.values())
            if Z('gm')!=Z('gs') or Z('v')!=Z('d') or Z('e')%2 or any(None in x.values() for x in REG.values()): erros.append(f"{S['id']}: as contas da série não batem")
            if [REG[t]['pts'] for t in ordem]!=sorted((REG[t]['pts'] for t in nm),reverse=True): erros.append(f"{S['id']}: lugares fora da ordem dos pontos")
            if any((t in F2['campeao']+F2['manutencao'])!=(LUG[t]<=S['apuram']) for t in nm): erros.append(f"{S['id']}: apurados não batem com a 2.ª fase")
    AT=lambda t:1+sum(y['gm']>REG[t]['gm'] for y in REG.values());DF=lambda t:1+sum(y['gs']<REG[t]['gs'] for y in REG.values());EQ={}
    for t in ordem:
        x=REG[t];L=sorted(H[t],key=lambda y:(y['data'] or '9',y['j'] or 99));V,W=leitura(L,x,None if P and not fi else (AT(t),DF(t),n)) if x['j'] else (['Por confirmar: faltam resultados desta equipa.'],)*2;cc=sum(bool(y['r']) for y in L)
        u5=[y for y in L if y['data']][-5:];u=[y['r'] for y in u5];f3={}
        if P and len(u)==5 and x['v']!=x['j']:
            # A forma só vale se não faltar nenhum jogo desde o primeiro dos cinco: uma jornada sem jogo só passa se for folga provada (todas as adversárias por defrontar jogaram com outras).
            pj=min((y['j'] for y in u5 if y['j']),default=1);JT=lambda t:{g['j'] for g in G if t in(g['casa'],g['fora'])}
            fa=[a for a in nm if a!=t and not any({a,t}=={g['casa'],g['fora']} for g in G)]
            if any(not y['data'] and (y['j'] or 99)>=pj for y in L) or any(m not in JT(t) and not(fi and all(m in JT(a) for a in fa)) for m in range(pj,jor+1)): u=[]
        if not P:
            ca=t in F['campeao'];gr=F['campeao'] if ca else F['manutencao'];jf=[q for q in F['jc' if ca else 'jm'] if t in q[1:3]]
            jg=lambda q:dict(j=q[4],data=q[0],casa=K(q[1]),fora=K(q[2]),golos=q[3])
            f3=dict(f3=dict(fase='campeao' if ca else 'manut',serie=None,adv=[K(a) for a in gr if a!=t],jogos=[jg(q) for q in jf]))
            tf=tab(gr,[(q[1],q[2],q[3]) for q in F['jc' if ca else 'jm'] if q[3]]);z=next(dict(y,pos=i) for i,y in enumerate(tf,1) if y['t']==t)
            if z['j']: f3['f3']['reg']=z
        if fi and t in F2['campeao']+F2['manutencao']:
            no=t in F2['campeao'];gr=F2['campeao' if no else 'manutencao'];f3=dict(f3=dict(fase='campeao' if no else 'manut',serie=None,adv=[K(a) for a in gr if a!=t],jogos=[dict(j=q[4],data=q[0],casa=K(q[1]),fora=K(q[2]),golos=q[3]) for q in F2['jc' if no else 'jm'] if t in q[1:3]]))
        kt_=S.get('kit',{}).get(t) or KIT.get(t)
        EQ[K(t)]=dict(sig=t,emblema=True if em[t]=='FEM-'+t else em[t] or False,nome=nm[t][0],curto=nm[t][1],cor=nm[t][2],cor2=nm[t][3],pos=LUG[t],reg={c:x[c] for c in('j','v','e','d','gm','gs','pts')},agora=None,forma=u if len(u)==5 and all(u) and x['j'] is not None else [],fortes=V,vigiar=W,res=L,conhecidos=cc,proximos=sorted(X[t],key=lambda y:y['data']),distancia=None,tecnica=[dict(nome=a,funcao=f) for a,f in S['tecnica'].get(t,[])],**f3,**({'nota':S['notas'][t]} if t in S['notas'] else {}),**({'kit':kt_} if kt_ else QF.get(t,{})),**(dict(ratq=AT(t),rdef=DF(t)) if fi else {}))
    jg=lambda g:dict(j=g['j'],data=g['data'],casa=K(g['casa']),fora=K(g['fora']),golos=g['golos'],hora=g.get('hora'));FE_=[g for g in G if g['golos'] and g['data']];fut=sorted((g for g in G if g['data'] and g['data']>=hoje and not g['golos']),key=lambda g:g['data'])
    ul=sorted((g for g in FE_ if g['j']>=jor-1),key=lambda g:(-g['j'],g['data'])) if not P else sorted(FE_,key=lambda g:(g['data'],g['j'] or 0),reverse=True)[:12]
    out.append(dict(id=S['id'],**(dict(f3=F2['id'],fase=True,final=True) if fi else {} if P else dict(f3=F['id'],fase=True)),simples=True,fem=True,jovem=True,nivel='Formação',fim=not P,parcial=True,inc=bool(P),prova=S['prova'],curto=S['curto'],assoc='FPF, futebol feminino',escalao=S['escalao'],jornada=jor,apuram=S['apuram'],zona=S['zona'],aviso=S['aviso'],ordem=[K(t) for t in ordem],equipas=EQ,jogos={},ultimos=[jg(g) for g in ul],proxima=[jg(g) for g in fut if g['data']==fut[0]['data']] if P and fut else [],marcadores=[]))
    print(S['id'],len(FE_),'resultados;',' '.join(ordem))
if erros: print('ERRO:','\n'.join(erros));sys.exit(1)
S=B['provas'][0];K=lambda t:S['k']+'-'+t;nm={t:x for t,*x in S['equipas']};lug={t:out[0]['equipas'][K(t)]['pos'] for t in nm};jg=lambda q:dict(j=q[4],data=q[0],casa=K(q[1]),fora=K(q[2]),golos=q[3]);kt=lambda T:[dict(x,t=K(x['t'])) for x in T];tf=lambda k,j:kt(tab(F[k],[(q[1],q[2],q[3]) for q in F[j] if q[3]]))
f3=dict(id=F['id'],fem=True,nivel='Formação',escalao='Sub-19',nome=F['nome'],curto='Sub-19, 2.ª fase',titulo='Liga Feminina Sub-19: 2.ª\u00a0fase',lead='Os seis primeiros discutem o título; os outros seis, a manutenção.',tc='Apuramento de campeão',tm='Manutenção e descida',resumo='Apuramento de campeão, a partir de 9 de janeiro',eq={K(t):dict(nome=x[0],curto=x[1],sig=t,emblema=True,serie='única',leg=f'{lug[t]}.º na 1.ª fase') for t,x in nm.items()},
  campeao=dict(texto=TX['campeao'],inicio='2027-01-09',tabela=tf('campeao','jc'),jogos=[jg(q) for q in F['jc']]),manutencao=dict(texto=TX['manutencao'],inicio='2027-01-09',equipas=[K(t) for t in F['manutencao']],series=[dict(nome='',tabela=tf('manutencao','jm'))],jogos=[jg(q) for q in F['jm']]))
f3=[f3]
if F2:
    Q=F2['campeao']+F2['manutencao'];W={t:(o,o['equipas']['F29-'+t]) for o in out for t in Q if 'F29-'+t in o['equipas']};K=lambda t:'F29-'+t
    if set(W)!=set(Q): print('ERRO: apurados sem série',set(Q)-set(W));sys.exit(1)
    f3.append(dict(id=F2['id'],fem=True,nivel='Formação',escalao='Sub-19',nome=F2['nome'],curto='Sub-19 II, 2.ª fase',titulo='II Divisão Feminina Sub-19: 2.ª\u00a0fase',lead='As duas primeiras de cada série e as duas melhores terceiras, em duas séries de oito.',tc='Série Norte',tm='Série Sul',resumo='Séries Norte e Sul, 16 equipas',
      eq={K(t):dict(nome=e['nome'],curto=e['curto'],sig=t,emblema=e['emblema'],serie=o['id'][-1].upper(),leg=f"{e['pos']}.º na Série {o['id'][-1].upper()}") for t,(o,e) in W.items()},
      campeao=dict(texto='Oito equipas, a duas voltas, em 14 jornadas, desde 5 de dezembro. Dos 12 jogos das três primeiras jornadas conhecem-se oito resultados: o Valadares Gaia ganhou os dois jogos de que se sabe o marcador e o Rio Ave perdeu os três. Como faltam resultados, ainda não há tabela.',inicio='2026-12-05',tabela=[],equipas=[K(t) for t in F2['campeao']],jogos=[jg(q) for q in F2['jc']]),
      manutencao=dict(texto='Oito equipas, a duas voltas, em 14 jornadas, desde 5 de dezembro. Na 1.ª jornada, o Atlético Ouriense ganhou 2–1 em Alverca, o Tondela empatou 1–1 com o Casa Pia e os Vidreiros ganharam por um resultado que falta confirmar. Depois, o Tondela ganhou 2–0 ao Amora e o Ferreiras 5–0 em Alverca. Como faltam resultados, ainda não há tabela.',inicio='2026-12-05',equipas=[K(t) for t in F2['manutencao']],series=[],jogos=[jg(q) for q in F2['jm']])))
json.dump(dict(atualizado=hoje,provas=out,fase3=f3),open(os.path.join(R,'femjovem.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print('escrito')
