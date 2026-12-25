# Lê no Soccerway os plantéis da Liga BPI e escreve base/jogadores_fem.json. Uso: python3 ferramentas/jogadores_fem.py AAAA-MM-DD
# Quem tem menos de 18 anos, ou idade por confirmar, fica sem nome (só conta em "omitidos").
import json,re,html,sys,os,subprocess,time
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');P_=os.path.join(R,'base/jogadores_fem.json');J=json.load(open(P_))
PG=dict(SLB='sl-benfica/8ho9ywWE',FCP='fc-porto/2JcvnGwA',BRA='braga/tCvTR3AO',SCP='sporting/jBZykU7D',VAL='valadares-gaia/ptyf6lcE',TOR='torreense/M1TGs4sT',RAC='racing-power/dhk96xlA',RIO='rio-ave/dQMPxLUb',VSC='vitoria-guimaraes/xhrc9v4i',MAR='maritimo/v9oafpx8')
NM={'Csiki Anna Julia':'Anna Csiki','Silva Sobrinho Nycole Raysla':'Nycole Raysla','Sousa Alves Lucia Catarina':'Lúcia Alves','Da Costa Angeline':'Angeline da Costa','Coelho Pimenta Agata Filipa Pinto':'Ágata Filipa Pimenta','Ramirez Gorgoso Emma':'Emma Ramírez','Carromeu Martins Joana David':'Joana Martins','Seppi Erin Louise':'Erin Seppi','Nunes Nicole Silva':'Nicole Nunes','Esteves Rocha Carolina':'Carolina Rocha','Freire Baleia Maria':'Maria Baleia','Beatriz Aleixo Jesus Debora':'Débora Jesus','Franca Soraya':'Soraya França','Lima Aline':'Aline Lima','Maia Ines':'Inês Maia','Marau Madalena':'Madalena Marau','Rufino Rafaela':'Rafaela Rufino','Weimer Janaina':'Janaína Weimer','Zidoi Gabi':'Gabi Zidoi','Nascimento Duda':'Duda Nascimento','Froya Brennskag-Dorsin':'Froya Dorsin','Barbara Latorre':'Bárbara Latorre','Nuria Mendoza':'Nuria Mendoza','Barbara Lopes':'Bárbara Lopes'};AC=dict(Ines='Inês',Goncalves='Gonçalves',Tristao='Tristão',Vania='Vânia',Leticia='Letícia',Negrao='Negrão',Fatima='Fátima',Alicia='Alícia',Nadia='Nádia',Beatriz='Beatriz',Cameirao='Cameirão',Encarnacao='Encarnação',Constanca='Constança',Barbara='Bárbara',Claudia='Cláudia',Vitoria='Vitória',Erica='Érica',Luis='Luís')
SEC={'Goalkeepers':'GR','Defenders':'DEF','Midfielders':'MED','Forwards':'AVA'};IDA={}
def le(h):
    m=re.search(r'id="(league-\w+)" class="[^"]*"\s*>\s*[^<]*BPI[^<]*<',h)
    if not m: return []
    i=h.find(f'id="{m[1]}-table"');j=h.find('squad-table',i+60);L={}
    for b in re.split(r'(?=<div class="lineupTable__title">)',h[i:j if j>0 else None])[1:]:
        sec=SEC.get(re.search(r'title">\s*([^<]+?)\s*<',b)[1])
        for r in b.split('<div class="lineupTable__row">')[1:] if sec else []:
            n=lambda k:int(re.sub(r'\D','',(re.search(r'cell--'+k+r'">\s*([^<]*?)\s*<',r) or [0,''])[1]) or 0)
            a=re.search(r'href="/player/([\w-]+)/\w+/">\s*([^<]+?)\s*</a>',r);v=[n(k) for k in('matchesPlayed','minutesPlayed','goal','yellowCard','redCard')];k=(a[1],n('jersey'))
            if k in L: L[k][2]=[x+y for x,y in zip(L[k][2],v)]   # o mesmo jogador em duas linhas
            else: L[k]=[html.unescape(a[2]),sec,v];IDA[k[0]]=n('age')
    return [(sl,num or None,*x) for (sl,num),x in L.items()]
for t,u in PG.items():
    if '--local' in sys.argv: h=open(os.path.join(sys.argv[-1],u.split('/')[1]+'.html'),errors='ignore').read()
    else: h=subprocess.run(['curl','-sL','-m','25',f'https://www.soccerway.com/team/{u}/squad/'],capture_output=True).stdout.decode('utf-8','ignore');time.sleep(5)
    L=le(h)
    if len(L)<15: print(f'{t}: página sem plantel, ficou o anterior');continue
    P=[];om=go=0;velhos={x[0] for x in J['plantel'].get(t,{}).get('j',[])}
    for sl,num,nome,sec,v in L:
        if IDA.get(sl,0)<18: om+=1;go+=v[2];continue
        w=nome.split();n=' '.join(w[1:]+w[:1]) if len(w)==2 else nome;n=NM.get(n) or ' '.join(AC.get(x,x) for x in n.split())
        if n not in velhos: print(f'{t}: nome novo, rever a ordem e os acentos: {n} (na fonte: {nome})')
        P.append([n,num,sec,*v])
    J['plantel'][t]=dict(j=P,omitidos=om,golos_omitidos=go);J['marcadores'][t]=[[x[0],x[5]] for x in sorted(P,key=lambda x:(-x[5],x[4])) if x[5]]
J['data']=sys.argv[1];json.dump(J,open(P_,'w'),ensure_ascii=False,indent=0);print('escrito')
