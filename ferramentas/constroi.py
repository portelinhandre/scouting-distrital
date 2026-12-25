#!/usr/bin/env python3
"""Lê base/provas.json e, para cada prova, os quatro ficheiros da pasta dela (a 1.ª Divisão está em base/). Valida e escreve dados.json. Uso: python3 ferramentas/constroi.py AAAA-MM-DD (data da atualização).
Sai com erro, sem tocar em dados.json, se alguma verificação falhar."""
import json,sys,os,collections,datetime,unicodedata,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
L=lambda n:json.load(open(os.path.join(R,'base',n+'.json'),encoding='utf-8'))
PROVAS=L('provas')
hoje=sys.argv[1] if len(sys.argv)>1 else datetime.date.today().isoformat()
n_=lambda s:unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()
def mi(m):
    if m is None: return None
    return int(str(m).split('+')[0])
def per(m): return min(5,(max(mi(m),1)-1)//15)
def prova(PV):
    J,C,CAL,OF=[L(os.path.join(PV['pasta'],n)) for n in('jogos','clubes','calendario','oficial')]
    erros,avisos=[],[]; nq=len(C); topo=4 if nq>=14 else 3; fa,fd=(nq-3,nq-4) if nq>=14 else (nq-2,nq-2)
    # --- validação
    vistos=set()
    for e in J:
        k=(e['casa'],e['fora']); q=f"J{e['j']} {k[0]}-{k[1]}"
        if k in vistos: erros.append(q+': repetido')
        vistos.add(k)
        if k[0] not in C or k[1] not in C: erros.append(q+': clube desconhecido'); continue
        if e['golos'] is None:
            if not e.get('decisao'): erros.append(q+': sem resultado')
            continue
        if e.get('sem_ficha'):
            if e['marcadores'] or e['onzes']: erros.append(q+': sem_ficha com golos ou onzes; tira o campo sem_ficha')
            avisos.append(q+': sem ficha'); continue
        for i,t in enumerate(k):
            if sum(g['eq']==t for g in e['marcadores'])!=e['golos'][i]: erros.append(f'{q}: marcadores de {t} não batem com o resultado')
            o=e['onzes'].get(t)
            if not o: avisos.append(f'{q}: sem onze de {t}'); continue
            x=o['titulares']+o['suplentes']
            if len(o['titulares'])!=11: erros.append(f'{q}: {t} tem {len(o["titulares"])} titulares')
            if len(set(x))!=len(x): erros.append(f'{q}: nome repetido em {t}')
        for g in e['marcadores']:
            if g['nome'] and e['onzes']:
                own=g['eq'] if g.get('tipo')!='ag' else (k[1] if g['eq']==k[0] else k[0])
                o=e['onzes'].get(own)
                if o and g['nome'] not in o['titulares']+o['suplentes']: erros.append(f"{q}: marcador {g['nome']} não está na ficha de {own}")
        ms=[mi(g['min']) for g in e['marcadores'] if g['min']]
        if ms!=sorted(ms): erros.append(q+': minutos dos golos fora de ordem')
    for j,l in collections.Counter(e['j'] for e in J).items():
        eq=[t for e in J if e['j']==j for t in(e['casa'],e['fora'])]
        if len(set(eq))!=len(eq): erros.append(f'jornada {j}: equipa repetida')
        if l!=PV['jogos']: avisos.append(f"jornada {j}: {l} jogos de {PV['jogos']}")
    # --- cálculo
    val=[e for e in J if e['golos'] and not e.get('decisao')]
    cron=sorted(J,key=lambda e:(e['data'],e['j']))
    def reg(js,t):
        r=dict(j=0,v=0,e=0,d=0,gm=0,gs=0,pts=0)
        for e in js:
            if t not in(e['casa'],e['fora']): continue
            a,b=e['golos'] if e['casa']==t else e['golos'][::-1]
            r['j']+=1; r['gm']+=a; r['gs']+=b
            if a>b: r['v']+=1; r['pts']+=3
            elif a==b: r['e']+=1; r['pts']+=1
            else: r['d']+=1
        return r
    T={t:reg(val,t) for t in C}
    for t in C: # derrotas administrativas contam 0 pontos e ficam fora de J, golos e forma
        T[t]['adm']=sum(1 for e in J if e.get('decisao')=='derrota_ambas' and t in(e['casa'],e['fora']))
        T[t]['pts']+=C[t].get('ajuste_pontos',0)
    ordem=sorted(C,key=lambda t:(-T[t]['pts'],-(T[t]['gm']-T[t]['gs']),-T[t]['gm'],C[t]['curto']))
    ult=max(e['j'] for e in J)
    if OF['jornada']==ult:
        for t in C:
            if OF['pontos'][t]!=T[t]['pts']: erros.append(f"{t}: {T[t]['pts']} pontos calculados, {OF['pontos'][t]} na tabela publicada")
            g=OF.get('golos',{}).get(t)
            if g and g!=[T[t]['gm'],T[t]['gs']]: erros.append(f"{t}: golos {T[t]['gm']}-{T[t]['gs']}, tabela {g}")
    else: avisos.append(f"tabela oficial é da jornada {OF['jornada']}, os jogos vão até à {ult}")
    for a in avisos: print('aviso',PV['curto']+':',a)
    if erros:
        print('\n'.join(f"ERRO ({PV['curto']}): "+x for x in erros)); return None
    top4=ordem[:4]
    rank=lambda f:{t:i+1 for i,t in enumerate(sorted(C,key=f))}
    ratq,rdef=rank(lambda t:-T[t]['gm']),rank(lambda t:T[t]['gs'])
    iguais=lambda c:{t:sum(T[u][c]==T[t][c] for u in C)>1 for t in C}
    P=['1–15','16–30','31–45','46–60','61–75','76–90']
    pl=lambda n,s,p:f'{n} {s if n==1 else p}'
    EQ={}; MARC=collections.Counter(); PEN=collections.Counter()
    for e in val:
        for g in e['marcadores']:
            if g['nome'] and g.get('tipo')!='ag':
                MARC[(g['nome'],g['eq'])]+=1; PEN[(g['nome'],g['eq'])]+=g.get('tipo')=='gp'
    for t in C:
        mine=[e for e in cron if t in(e['casa'],e['fora'])]; v=[e for e in mine if e in val]
        gm,gs=[0]*6,[0]*6; sm=0; prim=dict(v=0,e=0,d=0,n=0);ant=dict(v=0,e=0,d=0,n=0); sup=0; sf=0
        res=[]
        for e in mine:
            c=e['casa']==t; adv=e['fora'] if c else e['casa']; r=None
            if e in val:
                a,b=e['golos'] if c else e['golos'][::-1]; r='V' if a>b else 'E' if a==b else 'D'
                for g in e['marcadores']:
                    if g['min'] is None: sm+=1
                    else: (gm if g['eq']==t else gs)[per(g['min'])]+=1
                    if g['eq']==t and g['nome'] and g.get('tipo')!='ag' and t in e['onzes'] and g['nome'] in e['onzes'][t]['suplentes']: sup+=1
                if e.get('sem_ficha'): sm+=a+b; sf+=1
                if e['marcadores'] and not e.get('ordem_incerta'):
                    w=prim if e['marcadores'][0]['eq']==t else ant; w['n']+=1; w[r.lower()]+=1
            res.append(dict(id=f"j{e['j']}-{e['casa']}-{e['fora']}".lower(),j=e['j'],data=e['data'],casa=c,adv=adv,golos=e['golos'] and (e['golos'] if c else e['golos'][::-1]),r=r or 'A'))
        forma=[x['r'] for x in res if x['r']!='A']
        casa,fora=reg([e for e in v if e['casa']==t],t),reg([e for e in v if e['fora']==t],t)
        ct=reg([e for e in v if (set((e['casa'],e['fora']))-{t}).pop() in top4],t); u5=reg(v[-5:],t)
        zeros=sum(1 for x in res if x['r']!='A' and x['golos'][1]==0); brancos=sum(1 for x in res if x['r']!='A' and x['golos'][0]==0)
        v1=sum(1 for x in res if x['r']=='V' and x['golos'][0]-x['golos'][1]==1); d1=sum(1 for x in res if x['r']=='D' and x['golos'][1]-x['golos'][0]==1)
        def serie(ok):
            n=0
            for r in reversed(forma):
                if r not in ok: break
                n+=1
            return n
        # plantel
        us=collections.defaultdict(lambda:[0,0]); gr1=collections.Counter(); vm=[]
        for e in v+[x for x in mine if x.get('decisao') and x['onzes']]:
            o=e['onzes'].get(t)
            if not o: continue
            for i,n in enumerate(o['titulares']): us[n][0]+=1; gr1[n]+=i==0
            for n in o['suplentes']: us[n][1]+=1
        for e in mine:
            for x in e['vermelhos']:
                if x['eq']==t: vm.append(dict(nome=x['nome'],min=x['min'],j=e['j']))
        set_={n:s for s,l in C[t]['setores'].items() for n in l}
        pt=[]
        for n in list(us)+[n for n in set_ if n not in us]:
            s=set_.get(n) or ('GR' if gr1[n] else None); a,b=us[n] if n in us else (0,0)
            pt.append(dict(nome=n,setor=s,tit=a,sup=b,golos=MARC[(n,t)]))
        pt.sort(key=lambda x:(-x['tit'],-x['sup'],n_(x['nome'])))
        mm=sorted(((n,q,PEN[(n,t)]) for (n,u),q in MARC.items() if u==t),key=lambda x:(-x[1],n_(x[0])))
        nf=len([e for e in mine if t in e['onzes']])
        # leitura
        r=T[t]; F,W=[],[]
        if ratq[t]<=topo: F.append(f"Ataque: {r['gm']} golos, {'o melhor' if ratq[t]==1 else str(ratq[t])+'.º'} registo da prova.")
        if rdef[t]<=topo: F.append(f"Defesa: {r['gs']} golos sofridos, {'o melhor' if rdef[t]==1 else str(rdef[t])+'.º melhor'} registo da prova.")
        if prim['n']>=3 and prim['v']/prim['n']>=.7: F.append(f"Marcar primeiro: ganhou {'todos os '+str(prim['n'])+' jogos' if prim['v']==prim['n'] else str(prim['v'])+' dos '+str(prim['n'])+' jogos'} em que o fez{" (só jogos com ficha)" if sf else ""}.")
        if casa['j'] and casa['pts']/casa['j']>=1.8: F.append(f"Em casa: {casa['pts']} pontos em {pl(casa['j'],'jogo','jogos')}.")
        if fora['j'] and fora['pts']/fora['j']>=1.6: F.append(f"Fora: {fora['pts']} pontos em {pl(fora['j'],'jogo','jogos')}.")
        if serie('VE')>=3: F.append(f"Série de {serie('VE')} jogos sem perder.")
        if ant['n']>=3 and (3*ant['v']+ant['e'])/ant['n']>=1.3: F.append(f"Reage bem: {3*ant['v']+ant['e']} pontos em {ant['n']} jogos em que sofreu primeiro.")
        if zeros>=4: F.append(f"{zeros} jogos sem sofrer golos.")
        if len(mm)>=9: F.append(f"Golos repartidos por {len(mm)} jogadores.")
        if sup>=4: F.append(f"Banco: os suplentes marcaram {sup} golos.")
        if mm and mm[0][1]>=5: F.append(f"{mm[0][0]}: {mm[0][1]} golos.")
        if ct['j']>=2 and ct['pts']/ct['j']>=1.5: F.append(f"Contra o top 4 atual: {ct['pts']} pontos em {ct['j']} jogos.")
        if v1>=4: F.append(f"Jogos equilibrados: {v1} vitórias por um golo.")
        if ratq[t]>=fa: W.append(f"Pouco golo: {r['gm']} marcados, dos registos mais baixos da prova.")
        if rdef[t]>=fd: W.append(f"Defesa exposta: {r['gs']} golos sofridos em {r['j']} jogos.")
        if ant['n']>=3 and (3*ant['v']+ant['e'])/ant['n']<=.7: W.append(f"Sofrer primeiro: {pl(3*ant['v']+ant['e'],'ponto','pontos')} em {ant['n']} jogos.")
        if fora['j'] and fora['pts']/fora['j']<1.1: W.append(f"Fora: {pl(fora['pts'],'ponto','pontos')} em {pl(fora['j'],'jogo','jogos')}.")
        if casa['j'] and casa['pts']/casa['j']<1.1: W.append(f"Em casa: {pl(casa['pts'],'ponto','pontos')} em {pl(casa['j'],'jogo','jogos')}.")
        if serie('ED')>=3: W.append(f"Série de {serie('ED')} jogos sem ganhar.")
        if max(gs)>=4 and max(gs)/sum(gs)>=.25: W.append(f"Entre os minutos {P[gs.index(max(gs))]} sofreu {max(gs)} dos {r['gs']} golos.")
        if len(vm)>=3: W.append(f"Disciplina: {len(vm)} expulsões.")
        if brancos>=4: W.append(f"Ficou em branco em {brancos} jogos.")
        if zeros<=2: W.append('Ainda não teve jogos sem sofrer golos.' if zeros==0 else f"Só {pl(zeros,'jogo','jogos')} sem sofrer golos.")
        if mm and r['gm']>=8 and mm[0][1]/r['gm']>=.4: W.append(f"Dependência de {mm[0][0]}: {mm[0][1]} dos {r['gm']} golos.")
        if d1>=4: W.append(f"{d1} derrotas por um golo.")
        if ct['j']>=2 and ct['pts']/ct['j']<=.75: W.append(f"Contra o top 4 atual: {pl(ct['pts'],'ponto','pontos')} em {ct['j']} jogos.")
        feitos={(e['casa'],e['fora']) for e in J}
        px=[x for x in sorted(CAL,key=lambda x:(x['data'],x['j'])) if t in(x['casa'],x['fora']) and (x['casa'],x['fora']) not in feitos]
        EQ[t]={k:C[t].get(k) for k in('nome','curto','cor','cor2','campo','treinador','tecnica','equipamentos','marca','equip_nota','nota','taca','pos_fonte')}|dict(pos=ordem.index(t)+1,reg=r,casa=casa,fora=fora,top4=ct,u5=u5,ratq=ratq[t],rdef=rdef[t],forma=forma[-5:],gm=gm,gs=gs,sem_minuto=sm,sem_ficha=sf,primeiro=prim,sofre1=ant,zeros=zeros,brancos=brancos,v1=v1,d1=d1,res=res,plantel=pt,tem_setores=bool(C[t]['setores']),marcadores=mm,vermelhos=vm,fichas=nf,fortes=F[:5],vigiar=W[:5],proximos=[dict(j=x['j'],data=x['data'],casa=x['casa']==t,adv=x['fora'] if x['casa']==t else x['casa'],campo=x['campo'],hora=x.get('hora')) for x in px[:3]])
    jg={f"j{e['j']}-{e['casa']}-{e['fora']}".lower():e for e in J}
    prox=sorted((x for x in CAL if (x['casa'],x['fora']) not in {(e['casa'],e['fora']) for e in J}),key=lambda x:(x['data'],x['j']))
    pj=prox[0]['j'] if prox else None
    tudo=sorted(((n,t,q,PEN[(n,t)]) for (n,t),q in MARC.items()),key=lambda x:(-x[2],n_(x[0])))
    out=dict({k:PV.get(k) for k in('id','prova','curto','apuram','zona','adm','golos_nota','seguinte','cal_nota')},sem_ficha=sum(1 for e in J if e.get('sem_ficha')),aviso=OF.get('aviso'),jornada=ult,recente=cron[-1]['j'],ordem=ordem,equipas=EQ,jogos=jg,proxima=[x for x in prox if x['j']==pj],marcadores=tudo,avisos=avisos)
    print(f"ok {PV['curto']}: jornada {ult} | {len(J)} jogos | {sum(sum(e['golos']) for e in val)} golos")
    return out
S=[prova(p) for p in PROVAS]
if None in S: sys.exit(1)
a=[t for x in S for t in x['equipas']]
if len(set(a))!=len(a): print('ERRO: sigla repetida entre provas'); sys.exit(1)
f=os.path.join(R,'dados.json')
json.dump(dict(atualizado=hoje,assoc='AF Setúbal',escalao='Seniores',epoca='2026/27',provas=S),open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('escrito:',os.path.getsize(f),'bytes')
