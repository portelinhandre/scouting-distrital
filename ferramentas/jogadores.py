# Atualiza base/jogadores.json (plantéis e marcadores da Liga 3 e do Campeonato de Portugal).
# python3 ferramentas/jogadores.py AAAA-MM-DD --liga3            plantéis da Liga 3, no Soccerway (20 páginas, cerca de 2 minutos)
# python3 ferramentas/jogadores.py AAAA-MM-DD --cp /tmp/cp.json  marcadores do CP, do ficheiro criado por marcadores_cp.js
import html,json,os,re,subprocess,sys,time
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','base','jogadores.json');J=json.load(open(R,encoding='utf-8'));A=sys.argv[1:];hoje=A[0];novos=[];erros=[]
SEC={'Goalkeepers':'GR','Defenders':'DEF','Midfielders':'MED','Forwards':'AVA'}
def le(h):
    m=re.search(r'id="(league-\w+)" class="[^"]*"\s*>\s*Liga 3\s*<',h)
    if not m: return []
    i=h.find(f'id="{m[1]}-table"');j=h.find('squad-table',i+60);L={}
    for b in re.split(r'(?=<div class="lineupTable__title">)',h[i:j if j>0 else None])[1:]:
        sec=SEC.get(re.search(r'title">\s*([^<]+?)\s*<',b)[1])
        for r in b.split('<div class="lineupTable__row">')[1:] if sec else []:
            n=lambda k:int(re.sub(r'\D','',(re.search(r'cell--'+k+r'">\s*([^<]*?)\s*<',r) or [0,''])[1]) or 0)
            a=re.search(r'href="/player/([\w-]+)/\w+/">\s*([^<]+?)\s*</a>',r);v=[n(k) for k in('matchesPlayed','minutesPlayed','goal','yellowCard','redCard')];k=(a[1],n('jersey'))
            if k in L: L[k][2]=[x+y for x,y in zip(L[k][2],v)]   # o mesmo jogador em duas linhas
            else: L[k]=[html.unescape(a[2]),sec,v]
    return [(sl,num or None,*x) for (sl,num),x in L.items()]
if '--liga3' in A:
    N={}
    for s,(slug,i) in J['paginas'].items():
        h=subprocess.run(['curl','-sL','-m','25',f'https://www.soccerway.com/team/{slug}/{i}/squad/'],capture_output=True).stdout.decode('utf-8','ignore');L=le(h);time.sleep(5)
        if len(L)<15: erros.append(f'{s}: página sem plantel ({len(L)} jogadores), ficou o anterior');continue
        P=[]
        for sl,num,nome,sec,v in L:
            k=f'{s}/{sl}'
            if k not in J['nomes']: w=nome.split();J['nomes'][k]=' '.join(w[1:]+w[:1]) if len(w)==2 else nome;novos.append(f"{k}: {J['nomes'][k]} (na fonte: {nome})")
            P.append([J['nomes'][k],num,sec,*v])
        J['plantel'][s]=dict(j=P);J['marcadores'][s]=[[x[0],x[5]] for x in sorted(P,key=lambda x:(-x[5],x[4])) if x[5]]
    J['datas']['liga3']=hoje
if '--cp' in A:
    M={}
    for s,L in json.load(open(A[A.index('--cp')+1],encoding='utf-8')).items():
        for c,h in L:
            t=J['equipas_fs'].get(h[-1].split('/')[2]) if '/equipa/' in h[-1] else None
            if not t: novos.append(f'série {s}: {c} sem equipa na fonte, não entra');continue
            p=h[0].split('/');k=f'{t}/{p[2]}/{p[3]}'
            if k not in J['nomes_cp']: J['nomes_cp'][k]=[c[1],None];novos.append(f'{k}: {c[1]}')
            M.setdefault(t,{});n,q=J['nomes_cp'][k];a=M[t].get(n,[0,q]);M[t][n]=[a[0]+int(c[-1]),q]
    for t in set(J['equipas_fs'].values()):
        X=M.get(t,{});J['marcadores'][t]=sorted(([n,g] for n,(g,_) in X.items()),key=lambda x:-x[1]);G={q:g for g,q in X.values() if q}
        for x in J['plantel'].get(t,{}).get('j',[]): x[5]=G.get(x[0],0)
    J['datas']['cp']=hoje
json.dump(J,open(R,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print('Nomes novos, por rever em nomes ou nomes_cp:\n '+'\n '.join(novos) if novos else 'Sem nomes novos.');print('AVISO:\n '+'\n '.join(erros) if erros else 'escrito')
