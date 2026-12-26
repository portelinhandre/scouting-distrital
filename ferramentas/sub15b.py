# Constrói sub15b.json (Nacional Sub-15, II Divisão) a partir de base/sub15b.json: primeira fase, play-off e 3.ª fase. Sem nomes de jogadores, por serem menores.
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');B=json.load(open(os.path.join(R,'base/sub15b.json'),encoding='utf-8'))
hoje=sys.argv[1] if len(sys.argv)>1 else B['atualizado'];erros=[];out=[];K=lambda t:'S2-'+t
pl=lambda n,a,b:f"{n} {a if n==1 else b}"
IG=json.load(open(os.path.join(R,'base/emblemas_iguais.json')));tem=lambda t:os.path.exists(os.path.join(R,'emblemas',K(t)+'.png')) or IG.get(K(t),False)
F3=B['fase3'];nomes={};onde={}
# equipamentos do mesmo clube, já na plataforma (a página copia-os da equipa sénior)
from equip_jovens import eqj
KIT=dict(NOG='FEM-NOG',BRB='NAC-BRB',VSB='NAC-VSB',VAR='NAC-VAR',CHA='NAC-CHB',SAL='NAC-SAL',BEI='NAC-BEI',SAJ='NAC-SAJ',REA='NAC-REA',CAL='NAC-CAL',ELV='NAC-ELV',JUV='NAC-JUV',BEL='NAC-BEL',BAR='BAR')
COR=dict(CAA='#16264f')
def tabela(L,jogos):
    T={t:dict(t=K(t),j=0,v=0,e=0,d=0,gm=0,gs=0,pts=0) for t in L}
    for d,a,b,g in jogos:
        if not g: continue
        for t,(m,s) in((a,g),(b,g[::-1])):
            x=T[t];x['j']+=1;x['v']+=m>s;x['e']+=m==s;x['d']+=m<s;x['gm']+=m;x['gs']+=s;x['pts']+=3*(m>s)+(m==s)
    return sorted(T.values(),key=lambda x:(-x['pts'],x['gs']-x['gm'],-x['gm']))
def jogo(q): return dict(data=q[0],casa=K(q[1]),fora=K(q[2]),golos=q[3])
for S in B['series']:
    for t,n,c in S['equipas']: nomes[t]=(n,c);onde[t]=S['serie']
for t,n,c in F3['playoff']['extra']: nomes[t]=(n,c)
CA=F3['campeao'];MA=F3['manutencao'];manut=[t for t in nomes if t not in CA['equipas']]
if len(CA['equipas'])!=10 or any(t not in nomes for t in CA['equipas']): erros.append('apuramento de campeão: têm de ser 10 equipas conhecidas')
sm=[t for s in MA['series'] for t in s['equipas']]
if sm and sorted(sm)!=sorted(manut): erros.append(f"séries da manutenção: faltam {set(manut)-set(sm)}, a mais {set(sm)-set(manut)}")
grupo={t:CA['equipas'] for t in CA['equipas']}|{t:s['equipas'] for s in MA['series'] for t in s['equipas']}
jf=[('campeao',q) for q in CA['jogos']]+[('manut',q) for q in MA['jogos']]
for _,q in jf:
    if q[1] not in grupo or q[2] not in grupo.get(q[1],[]) or q[1]==q[2]: erros.append(f'jogo da 3.ª fase com equipas de grupos diferentes: {q}')
    if q[3] and q[0]>hoje: erros.append(f'resultado com data futura: {q}')
if len({(q[1],q[2]) for _,q in jf})!=len(jf): erros.append('jogos repetidos na 3.ª fase')
if erros: print('ERRO:','\n'.join(erros));sys.exit(1)
for S in B['series']:
    L=[t for t,_,_ in S['equipas']];J={}
    for i,l in enumerate(B['matriz'].split('|')):
        for p in l.split():
            a,b=[L[int(x)-1] for x in p.split('-')];J[(a,b)]=dict(j=i+1,data=B['datas'][i],golos=None,of=None)
    if len(L)!=12 or len({frozenset(k) for k in J})!=66: erros.append('calendário incompleto '+S['serie'])
    for r in S['resultados']:
        x=J.get((r['casa'],r['fora']))
        if not x or x['j']!=r['j']: erros.append(f'jogo fora do calendário: {r}');continue
        x['golos']=r['golos'];x['data']=r['data'] or x['data'];x['of']=r.get('oficial')
    tab=S['tabela'];n=len(tab)
    if sorted(x['t'] for x in tab)!=sorted(L): erros.append('equipas da tabela '+S['serie'])
    if sum(x['v'] for x in tab)!=sum(x['d'] for x in tab) or sum(x['gm'] for x in tab)!=sum(x['gs'] for x in tab): erros.append('somas da tabela '+S['serie'])
    if [x['pts'] for x in tab]!=sorted((x['pts'] for x in tab),reverse=True): erros.append('ordem da tabela '+S['serie'])
    AT={x['t']:1+sum(y['gm']>x['gm'] for y in tab) for x in tab};DF={x['t']:1+sum(y['gs']<x['gs'] for y in tab) for x in tab};EQ={}
    for pos,x in enumerate(tab,1):
        t=x['t'];res=[]
        if x['v']+x['e']+x['d']!=x['j'] or 3*x['v']+x['e']!=x['pts']: erros.append(f'linha da tabela: {x}')
        for (a,b),q in J.items():
            if t not in(a,b): continue
            c=a==t;v=lambda g:g if c or not g else g[::-1];o=v(q['of'] or q['golos'])
            res.append(dict(j=q['j'],data=q['data'],casa=c,adv=K(b if c else a),golos=q['golos'],r=o and('V' if o[0]>o[1] else 'E' if o[0]==o[1] else 'D'),o=o)|({'of':q['of']} if q['of'] else {}))
        res.sort(key=lambda q:q['j']);con=[q for q in res if q['golos']]
        som=[sum(q['o'][0] for q in con),sum(q['o'][1] for q in con)]+[sum(q['r']==k for q in con) for k in'VED']
        tb=[x[k] for k in('gm','gs','v','e','d')]
        if (som!=tb) if len(con)==x['j'] else any(p>q for p,q in zip(som,tb)): erros.append(f'{t}: resultados {som}, tabela {tb}')
        F,W=[],[]
        if AT[t]<=3: F.append(f"Ataque: {x['gm']} golos em 11 jogos.")
        if DF[t]<=3: F.append(f"Defesa: só {x['gs']} golos sofridos em 11 jogos.")
        if AT[t]>=n-2: W.append(f"Pouco golo: {x['gm']} marcados em 11 jogos.")
        if DF[t]>=n-2: W.append(f"Defesa exposta: {x['gs']} golos sofridos em 11 jogos.")
        if x['v']>=7: F.append(f"Ganha com regularidade: {x['v']} vitórias em 11 jogos.")
        if x['d']<=2: F.append(f"Difícil de bater: {pl(x['d'],'derrota','derrotas')} em 11 jogos.")
        if x['e']>=4: W.append(f"Muitos empates: {x['e']} em 11 jogos.")
        if x['d']>=6: W.append(f"{x['d']} derrotas em 11 jogos.")
        if x['v']==0: W.append('Sem vitórias na primeira fase.')
        u=res[-5:];ok=all(q['golos'] for q in u)
        if len(con)==11:
            for k,nm in((True,'em casa'),(False,'fora')):
                q=[z for z in res if z['casa']==k];p=sum(3*(z['r']=='V')+(z['r']=='E') for z in q)
                if p>=.75*3*len(q): F.append(f"Forte {nm}: {p} pontos em {len(q)} jogos.")
                elif p<=.2*3*len(q): W.append(f"Fraco {nm}: {pl(p,'ponto','pontos')} em {len(q)} jogos.")
            z=sum(q['o'][1]==0 for q in res)
            if z>=5: F.append(f"{z} jogos sem sofrer golos.")
        if ok:
            p=sum(3*(q['r']=='V')+(q['r']=='E') for q in u);txt=f"Últimos cinco jogos: {pl(p,'ponto','pontos')}, golos {sum(q['o'][0] for q in u)}–{sum(q['o'][1] for q in u)}."
            (F if p>=10 else W if p<=4 else []).append(txt)
        for q in res: q.pop('o')
        fc='campeao' if t in CA['equipas'] else 'manut';mj=sorted([q for _,q in jf if t in q[1:3]],key=lambda q:q[0])
        f3=dict(fase=fc,serie=next((s['nome'] for s in MA['series'] if t in s['equipas']),None),adv=[K(a) for a in grupo.get(t,[]) if a!=t],jogos=[jogo(q) for q in mj])
        if any(q[3] for q in mj):
            G=grupo[t];f3['reg']=next(dict(y,pos=i) for i,y in enumerate(tabela(G,[q for _,q in jf if q[1] in G]),1) if y['t']==K(t))
        EQ[K(t)]=dict(sig=t,emblema=tem(t),nome=nomes[t][0],curto=nomes[t][1],cor=COR.get(t,'#0c3f48'),cor2='#ffc53d',pos=pos,reg={k:x[k] for k in('j','v','e','d','gm','gs','pts')},agora=None,forma=[q['r'] for q in u] if ok else [],fortes=F[:5],vigiar=W[:5],res=res,conhecidos=len(con),proximos=[],f3=f3,tecnica=[dict(nome=a,funcao=f) for a,f in B['tecnica'].get(t,{}).get('l',[])],**({'kit':KIT[t]} if t in KIT else eqj('sub15b',t)))
    con=[dict(j=q['j'],data=q['data'],casa=K(a),fora=K(b),golos=q['golos']) for (a,b),q in J.items() if q['golos']]
    ult=[q for q in con if q['j']>=10]
    out.append(dict(id=S['id'],f3='s2f',simples=True,fim=True,prova=f"Nacional Sub-15, II\u00a0Divisão, Série\u00a0{S['serie']}",curto=f"II Div. Série {S['serie']}",assoc='FPF',escalao='Sub-15',jornada=11,apuram=2,zona=S['zona'],
      aviso=('Primeira fase concluída. '+('Todos os 66 resultados são conhecidos.' if len(con)==66 else f'Conhecem-se {len(con)} dos 66 resultados.')+(' '+S['nota'] if S['nota'] else '')),
      ordem=[K(x['t']) for x in tab],equipas=EQ,jogos={},ultimos=sorted(ult,key=lambda q:-q['j']),proxima=[],marcadores=[]))
    print('Série',S['serie'],len(con),'de 66 resultados')
erros+=[f'equipa técnica de equipa desconhecida: {t}' for t in B['tecnica'] if t not in nomes]
if erros: print('ERRO:','\n'.join(erros));sys.exit(1)
fase3=dict(id='s2f',escalao='Sub-15',nome='3.ª fase',curto='II Div. 3.ª fase',titulo='Nacional Sub-15, II\u00a0Divisão: 3.ª\u00a0fase',lead='Dez equipas vão ao apuramento de campeão e quarenta à manutenção.',resumo='Apuramento de campeão, manutenção e play-off',eq={K(t):dict(nome=n,curto=c,sig=t,emblema=tem(t),serie=onde.get(t)) for t,(n,c) in nomes.items()},
  playoff=dict(texto=F3['playoff']['texto'],ordem=[K(t) for t in F3['playoff']['ordem']],jogos=[jogo(q) for q in F3['playoff']['jogos']]),
  campeao=dict(texto=CA['texto'],inicio=CA['inicio'],tabela=tabela(CA['equipas'],CA['jogos']),jogos=[jogo(q) for q in CA['jogos']]),
  manutencao=dict(texto=MA['texto'],inicio=MA['inicio'],equipas=[K(t) for t in manut],series=[dict(nome=s['nome'],tabela=tabela(s['equipas'],[q for q in MA['jogos'] if q[1] in s['equipas']])) for s in MA['series']],jogos=[jogo(q) for q in MA['jogos']]))
json.dump(dict(atualizado=hoje,provas=out,fase3=fase3),open(os.path.join(R,'sub15b.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print('escrito')
