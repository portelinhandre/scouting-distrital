# Constrói sub19.json (Nacional Sub-19, I Divisão) a partir de base/sub19.json, com a primeira fase em curso ou concluída. Plantéis: equip_jovens.py.
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');B=json.load(open(os.path.join(R,'base/sub19.json'),encoding='utf-8'))
hoje=sys.argv[1] if len(sys.argv)>1 else B['atualizado'];erros=[];out=[];K=lambda t:'S19-'+t
pl=lambda n,a,b:f"{n} {a if n==1 else b}"
# equipamentos do mesmo clube, já na plataforma (a página copia-os da equipa sénior)
from equip_jovens import eqj
from equip_jovens import plantel,PLANTEIS as PL
KIT=dict(BRA='NAC-BRB',VSC='NAC-VSB',ALV='NAC-ALB',MAF='NAC-MAF',STC='NAC-SCB')
todas={t for S in B['series'] for t,_,_ in S['equipas']}
erros+=[f'plantel de equipa desconhecida: {k}' for k in PL if k.startswith(K('')) and k[4:] not in todas]
erros+=[f'equipa técnica de equipa desconhecida: {t}' for t in B['tecnica'] if t not in todas]
erros+=[f'falta o emblema {K(t)}' for t in sorted(todas) if not os.path.exists(os.path.join(R,'emblemas',K(t)+'.png'))]
for S in B['series']:
    nm={t:(n,c) for t,n,c in S['equipas']};G=S['jogos'];F=[g for g in G if g['golos']];T={t:dict(t=t,j=0,v=0,e=0,d=0,gm=0,gs=0,pts=0) for t in nm};n=len(nm);H={t:[] for t in nm}
    if len(G)!=90 or {(g['casa'],g['fora']) for g in G}!={(a,b) for a in nm for b in nm if a!=b}: erros.append('calendário incompleto '+S['serie'])
    for j in range(1,19):
        if len({t for g in G if g['j']==j for t in(g['casa'],g['fora'])})!=10: erros.append(f"{S['serie']}: equipas repetidas na {j}.ª jornada")
    for g in F:
        if g['data']>hoje: erros.append(f'resultado com data futura: {g}')
        for t,a,c,(m,s) in((g['casa'],g['fora'],True,g['golos']),(g['fora'],g['casa'],False,g['golos'][::-1])):
            x=T[t];x['j']+=1;x['v']+=m>s;x['e']+=m==s;x['d']+=m<s;x['gm']+=m;x['gs']+=s;x['pts']+=3*(m>s)+(m==s)
            H[t].append(dict(j=g['j'],data=g['data'],casa=c,adv=K(a),golos=g['golos'],r='V' if m>s else 'E' if m==s else 'D',m=m,s=s))
    # desempate: pontos e golos entre as equipas empatadas e, depois, a diferença e os golos marcados na prova
    def cd(x):
        E={y['t'] for y in T.values() if y['pts']==x['pts']};Z=[g for g in F if g['casa'] in E and g['fora'] in E and x['t'] in(g['casa'],g['fora'])];o=[g['golos'] if g['casa']==x['t'] else g['golos'][::-1] for g in Z]
        return (-sum(3*(m>s)+(m==s) for m,s in o),sum(s-m for m,s in o))
    tab=sorted(T.values(),key=lambda x:(-x['pts'],*cd(x),x['gs']-x['gm'],-x['gm']));P=S['pontos']
    jor=max(j for j in range(1,19) if any(g['j']==j for g in F));fim=len(F)==90
    # conferência com os pontos de uma tabela publicada, quando é da mesma jornada
    if P['jornada']==jor and P['pts']!={t:x['pts'] for t,x in T.items()}: erros.append(f"{S['serie']}: pontos diferentes dos publicados: "+str({t:(x['pts'],P['pts'].get(t)) for t,x in T.items() if x['pts']!=P['pts'].get(t)}))
    AT={x['t']:1+sum(y['gm']>x['gm'] for y in tab) for x in tab};DF={x['t']:1+sum(y['gs']<x['gs'] for y in tab) for x in tab};EQ={}
    for pos,x in enumerate(tab,1):
        t=x['t'];q=x['j'];pd=sorted(H[t],key=lambda z:(z['data'],z['j']));L=sorted(H[t],key=lambda z:z['j']);V,W=[],[];ps=lambda Z:sum(3*(z['r']=='V')+(z['r']=='E') for z in Z)
        if AT[t]<=3: V.append(f"Ataque: {x['gm']} golos em {q} jogos.")
        if DF[t]<=3: V.append(f"Defesa: só {x['gs']} golos sofridos em {q} jogos.")
        if AT[t]>=n-2: W.append(f"Pouco golo: {x['gm']} marcados em {q} jogos.")
        if DF[t]>=n-2: W.append(f"Defesa exposta: {x['gs']} golos sofridos em {q} jogos.")
        if x['v']>=.6*q: V.append(f"Ganha com regularidade: {x['v']} vitórias em {q} jogos.")
        if x['d']<=.2*q: V.append(f"Difícil de bater: {pl(x['d'],'derrota','derrotas')} em {q} jogos.")
        if x['e']>=.35*q: W.append(f"Muitos empates: {x['e']} em {q} jogos.")
        if x['d']>=.5*q: W.append(f"{x['d']} derrotas em {q} jogos.")
        for k,c in((True,'em casa'),(False,'fora')):
            z=[y for y in L if y['casa']==k];p=ps(z)
            if p>=.6*3*len(z): V.append(f"Forte {c}: {p} pontos em {len(z)} jogos.")
            elif p<=.27*3*len(z): W.append(f"Fraco {c}: {pl(p,'ponto','pontos')} em {len(z)} jogos.")
        z=sum(y['s']==0 for y in L);b=sum(y['m']==0 for y in L)
        if z>=6: V.append(f"{z} jogos sem sofrer golos.")
        if b>=6: W.append(f"Ficou em branco em {b} jogos.")
        u=pd[-5:];p=ps(u);tx=f"Últimos cinco jogos: {pl(p,'ponto','pontos')}, golos {sum(y['m'] for y in u)}–{sum(y['s'] for y in u)}."
        (V if p>=10 else W if p<=4 else []).append(tx)
        px=[dict(j=g['j'],data=g['data'],hora=g.get('hora'),casa=g['casa']==t,adv=K(g['fora'] if g['casa']==t else g['casa'])) for g in sorted((g for g in G if not g['golos'] and t in(g['casa'],g['fora'])),key=lambda g:(g['data'],g['j']))]
        dist=None
        if not fim:
            c4,c5=tab[3]['pts'],tab[4]['pts'];falta=3*(18-q)
            if pos<=4: d=x['pts']-c5;mx=max(y['pts']+3*(18-y['j']) for y in tab[4:]);dist='Já garantiu o apuramento de campeão.' if x['pts']>mx else (f"{pl(d,'ponto','pontos')} acima do 5.º lugar, o primeiro da manutenção." if d else 'Em igualdade de pontos com o 5.º lugar, o primeiro da manutenção.')
            else: d=c4-x['pts'];dist='Já não chega aos quatro primeiros: vai jogar a manutenção.' if d>falta else (f"A {pl(d,'ponto','pontos')} do 4.º lugar, o último do apuramento de campeão, com {falta} por disputar." if d else 'Em igualdade de pontos com o 4.º lugar, o último do apuramento de campeão.')
        for y in L: y.pop('m');y.pop('s')
        EQ[K(t)]=dict(**plantel(K(t)),sig=t,emblema=True,nome=nm[t][0],curto=nm[t][1],cor='#0c3f48',cor2='#ffc53d',pos=pos,reg={c:x[c] for c in('j','v','e','d','gm','gs','pts')},agora=None,forma=[y['r'] for y in u],fortes=V[:5],vigiar=W[:5],res=L,conhecidos=len(L),proximos=px,distancia=dist,tecnica=[dict(nome=a,funcao=f) for a,f in B['tecnica'].get(t,{}).get('l',[])],**({'kit':KIT[t]} if t in KIT else eqj('sub19',t)))
    ded=sum(bool(g.get('deduzido')) for g in F);atr=[g for g in G if not g['golos'] and g['j']<=jor];pj=min((g['j'] for g in G if not g['golos']),default=0)
    jg=lambda g:dict(j=g['j'],data=g['data'],casa=K(g['casa']),fora=K(g['fora']),golos=g['golos'],hora=g.get('hora'))
    out.append(dict(id=S['id'],simples=True,fim=fim,prova=f"Nacional Sub-19, I\u00a0Divisão, Série\u00a0{S['serie']}",curto=f"I Div. {S['serie']}",assoc='FPF',escalao='Sub-19',jornada=jor,apuram=4,
      zona='A linha separa os quatro primeiros, que seguem para o apuramento de campeão, dos seis que jogam a manutenção.',
      aviso=(f'Primeira fase concluída, com os 90 resultados.' if fim else f"Conhecem-se {'todos os ' if not atr else ''}{len(F)} resultados até à {jor}.ª jornada"+(f"; {pl(len(atr),'está em atraso ou por confirmar','estão em atraso ou por confirmar')}" if atr else '')+f". Faltam {18-jor} das 18 jornadas." if jor<17 else f"Conhecem-se {len(F)} dos 90 resultados. "+('Falta a última jornada.' if jor==17 else 'Faltam jogos por confirmar.'))+(f' {ded} dos resultados foram deduzidos das tabelas publicadas, sem notícia direta.' if ded else ''),
      ordem=[K(x['t']) for x in tab],equipas=EQ,jogos={},ultimos=[jg(g) for g in sorted(F,key=lambda g:(g['data'],g['j']),reverse=True)[:10]],proxima=[jg(g) for g in G if g['j']==pj and not g['golos']],marcadores=[]))
    print(S['serie'],len(F),'de 90 resultados, jornada',jor)
if erros: print('ERRO:','\n'.join(erros));sys.exit(1)
json.dump(dict(atualizado=hoje,provas=out),open(os.path.join(R,'sub19.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print('escrito')
