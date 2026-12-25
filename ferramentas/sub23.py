# Constrói sub23.json (Liga Next Gen, a antiga Liga Revelação, sub-23) a partir de base/sub23.json: primeira fase (tabela única, 160 jogos) e 2.ª fase. Jogadores: só maiores de 18 anos, de base/jogadores_s23.json.
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');B=json.load(open(os.path.join(R,'base/sub23.json'),encoding='utf-8'))
hoje=sys.argv[1] if len(sys.argv)>1 else B['atualizado'];erros=[];out=[];K=lambda t:'S23-'+t;JS=json.load(open(os.path.join(R,'base/jogadores_s23.json'),encoding='utf-8'))
def jog(t,gm):
    m=JS['marcadores'][t];g=dict((JS['adultos'][i][0],q) for i,q in m['j']);p=JS['plantel'][t];sg=sum(g.values())+m['omitidos']
    if sg>gm: erros.append(f'{t}: os marcadores somam {sg} golos, a tabela {gm}')
    return dict(plantel=[dict(nome=n,num=u,setor=s,g=g.get(n,0)) for n,u,s in p['j']],plantel_fonte=p['fonte'],parcial=p['parcial'],omitidos=p['omitidos'],marcadores=sorted(([n,q] for n,q in g.items()),key=lambda x:-x[1]),golos_omitidos=m['omitidos'],sem_autor=gm-sg)

pl=lambda n,a,b:f"{n} {a if n==1 else b}"
# equipamentos do mesmo clube, já na plataforma (a página copia-os da equipa sénior)
from equip_jovens import eqj
KIT=dict(BRA='NAC-BRB',STC='NAC-SCB')
todas={t for t,_,_ in B['equipas']};F2=B['fase2'];CA=F2['campeao'];MA=F2['taca']
erros+=[f'equipa técnica de equipa desconhecida: {t}' for t in B['tecnica'] if t not in todas]
erros+=[f'falta o emblema {K(t)}' for t in sorted(todas) if not os.path.exists(os.path.join(R,'emblemas',K(t)+'.png'))]
def tabela(eq,jogos):
    T={t:dict(t=K(t),j=0,v=0,e=0,d=0,gm=0,gs=0,pts=0) for t in eq}
    for _,a,b,g,_ in jogos:
        if g:
            for t,m,s in((a,*g),(b,*g[::-1])): x=T[t];x['j']+=1;x['v']+=m>s;x['e']+=m==s;x['d']+=m<s;x['gm']+=m;x['gs']+=s;x['pts']+=3*(m>s)+(m==s)
    return sorted(T.values(),key=lambda x:(-x['pts'],x['gs']-x['gm'],-x['gm']))
jogo=lambda q:dict(data=q[0],casa=K(q[1]),fora=K(q[2]),golos=q[3],j=q[4])
for f in(CA,MA):
    for d,a,b,g,j in f['jogos']:
        if g and d>hoje: erros.append(f'2.ª fase, resultado com data futura: {a}-{b}')
        if len({tuple(q[1:3]) for q in f['jogos']})!=len(f['jogos']): erros.append('2.ª fase: jogo repetido')
for S in [dict(B,id='s23',serie='única')]:
    nm={t:(n,c) for t,n,c in S['equipas']};G=S['jogos'];F=[g for g in G if g['golos']];T={t:dict(t=t,j=0,v=0,e=0,d=0,gm=0,gs=0,pts=0) for t in nm};n=len(nm);H={t:[] for t in nm}
    if len(G)!=160 or len({frozenset((g['casa'],g['fora'])) for g in G})!=160: erros.append('calendário incompleto '+S['serie'])
    for j in range(1,17):
        if len({t for g in G if g['j']==j for t in(g['casa'],g['fora'])})!=20: erros.append(f"{S['serie']}: equipas repetidas na {j}.ª jornada")
    for g in F:
        if g['data']>hoje: erros.append(f'resultado com data futura: {g}')
        for t,a,c,(m,s) in((g['casa'],g['fora'],True,g['golos']),(g['fora'],g['casa'],False,g['golos'][::-1])):
            x=T[t];x['j']+=1;x['v']+=m>s;x['e']+=m==s;x['d']+=m<s;x['gm']+=m;x['gs']+=s;x['pts']+=3*(m>s)+(m==s)
            H[t].append(dict(j=g['j'],data=g['data'],casa=c,adv=K(a),golos=g['golos'],r='V' if m>s else 'E' if m==s else 'D',m=m,s=s))
    # desempate: diferença de golos e golos marcados na prova
    tab=sorted(T.values(),key=lambda x:(-x['pts'],x['gs']-x['gm'],-x['gm']));P=S['pontos'];lug={x['t']:i for i,x in enumerate(tab,1)}
    jor=max(j for j in range(1,17) if any(g['j']==j for g in F));fim=len(F)==160
    # conferência com os pontos de uma tabela publicada, quando é da mesma jornada
    if P['jornada']==jor and P['pts']!={t:x['pts'] for t,x in T.items()}: erros.append(f"{S['serie']}: pontos diferentes dos publicados: "+str({t:(x['pts'],P['pts'].get(t)) for t,x in T.items() if x['pts']!=P['pts'].get(t)}))
    if P['jornada']==jor and P['ordem']!=[x['t'] for x in tab]: erros.append('ordem diferente da publicada: '+' '.join(x['t'] for x in tab))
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
        ca=t in CA['equipas'];gr=CA['equipas'] if ca else next(q['equipas'] for q in MA['series'] if t in q['equipas']);jf=(CA if ca else MA)['jogos'];mj=sorted((q for q in jf if t in q[1:3]),key=lambda q:q[0])
        f3=dict(fase='campeao' if ca else 'manut',serie=None if ca else next(q['nome'] for q in MA['series'] if t in q['equipas']),adv=[K(a) for a in gr if a!=t],jogos=[jogo(q) for q in mj])
        if any(q[3] for q in mj): f3['reg']=next(dict(y,pos=i) for i,y in enumerate(tabela(gr,[q for q in jf if q[1] in gr]),1) if y['t']==K(t))
        nota='' if ca or len(mj)==10 else 'Da 2.ª fase só se conhece parte do calendário: '+pl(len(mj),'jogo','jogos')+' de 10.'
        for y in L: y.pop('m');y.pop('s')
        EQ[K(t)]=dict(sig=t,emblema=True,nome=nm[t][0],curto=nm[t][1],cor='#0c3f48',cor2='#ffc53d',pos=pos,reg={c:x[c] for c in('j','v','e','d','gm','gs','pts')},agora=None,forma=[y['r'] for y in u],fortes=V[:5],vigiar=W[:5],res=L,conhecidos=len(L),proximos=[],f3=f3,**({'nota':nota} if nota else {}),**jog(t,x['gm']),tecnica=[dict(nome=a,funcao=f) for a,f in B['tecnica'].get(t,{}).get('l',[])],**({'kit':KIT[t]} if t in KIT else eqj('sub23',t)))
    ul=sorted((g for g in F if g['j']>=jor-1),key=lambda g:(-g['j'],g['data']))
    out.append(dict(id='s23',f3='s23f',simples=True,fim=fim,prova='Liga Next Gen (antiga Liga Revelação)',curto='Liga Next Gen',assoc='FPF, sub-23',escalao='Sub-23',jornada=jor,apuram=8,
      zona='A linha separa os oito primeiros, que jogam o apuramento de campeão, dos doze que jogam o acesso à Taça Next Gen. Cada equipa fez 16 jogos e não defrontou todas as outras.',
      aviso=f'Conhecem-se {len(F)} dos 160 resultados.' if not fim else 'Primeira fase concluída, com os 160 resultados.',data_jog=JS['data'],ordem=[K(x['t']) for x in tab],equipas=EQ,jogos={},ultimos=[dict(j=g['j'],data=g['data'],casa=K(g['casa']),fora=K(g['fora']),golos=g['golos']) for g in ul],proxima=[],marcadores=sorted(([JS['adultos'][i][0],K(t),g] for t in JS['marcadores'] for i,g in JS['marcadores'][t]['j']),key=lambda m:-m[2])[:20]))
    print(len(F),'de 160 resultados, jornada',jor)
if erros: print('ERRO:','\n'.join(erros));sys.exit(1)
fase3=dict(id='s23f',escalao='Sub-23',nome='2.ª fase',curto='2.ª fase',titulo='Liga Next Gen: 2.ª\u00a0fase',lead='Os oito primeiros discutem o título; os outros doze, o acesso à Taça Next Gen.',tc='Apuramento de campeão',tm='Acesso à Taça Next Gen',resumo='Apuramento de campeão, a partir de 5 de janeiro',eq={K(t):dict(nome=n,curto=c,sig=t,emblema=True,serie='única',leg=f'{lug[t]}.º na 1.ª fase') for t,n,c in B['equipas']},
  campeao=dict(texto='Oito equipas a duas voltas, em 14 jornadas, de 5 de janeiro a 27 de abril. O primeiro é campeão; os seis primeiros vão aos quartos de final da Taça Next Gen, e o 7.º e o 8.º à fase preliminar.',inicio='2027-01-05',tabela=tabela(CA['equipas'],CA['jogos']),jogos=[jogo(q) for q in CA['jogos']]),
  manutencao=dict(texto='Doze equipas em duas séries de seis, a duas voltas, de 19 de janeiro a 27 de abril. O apuramento é para a fase preliminar da Taça Next Gen; as notícias não coincidem se passa só o primeiro de cada série ou os dois primeiros. Do calendário conhecem-se a 1.ª e a 6.ª jornada e todos os jogos do Gil Vicente e do Benfica.',inicio='2027-01-19',equipas=[K(t) for q in MA['series'] for t in q['equipas']],series=[dict(nome=q['nome'],tabela=tabela(q['equipas'],[g for g in MA['jogos'] if g[1] in q['equipas']])) for q in MA['series']],jogos=[jogo(q) for q in MA['jogos']]))
json.dump(dict(atualizado=hoje,provas=out,fase3=fase3),open(os.path.join(R,'sub23.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print('escrito')
