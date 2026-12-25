#!/usr/bin/env python3
"""Procura no feed público do Jornal de Desporto os jogos que ainda não estão em base/jogos.json,
descarrega capa e ficha para trabalho/ e lista também as notícias recentes. Só usa a biblioteca padrão.
Uso: python3 ferramentas/recolhe.py [--teste J]   (--teste finge que a jornada J ainda não foi recolhida)"""
import json,os,re,html,sys,urllib.request
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); W=os.path.join(R,'trabalho'); os.makedirs(W,exist_ok=True)
import urllib.parse
FEED='https://www.jornaldedesporto.pt/feeds/posts/default/-/%s?alt=json&max-results=80'
# etiquetas do feed (a grafia varia) e nomes usados nos títulos, por divisão
DIV={'1':(['1.ª Divisão AF Setúbal'],['1'],{'amora b':'AMO','pescadores':'PES','charneca':'CHA','charneca de caparica':'CHA','v. gama':'VGA','vasco da gama':'VGA','lagameças':'LAG','co montijo':'CMO','moitense':'MOI','seixal':'SEI','seixal 1925':'SEI','c. piedade':'CPI','cova da piedade':'CPI','alfarim':'ALF','com. indústria':'CIN','comércio indústria':'CIN','u. santiago':'USA','sesimbra':'SES','palmelense':'PAL','barreirense':'BAR','grandolense':'GRA'}),
'2':(['2.ª Divisão AF Setúbal','2. ª Divisão AF Setúbal','2.ª Divisão da AF Setúbal'],['2a','2b'],{'afonsoeirense': 'AFO', 'melidense': 'MEL', 'samouquense': 'SAM', 'alcochetense': 'ALC', 'quintajense': 'QUI', 'bairro do olival': 'OLI', 'carvalhal': 'CAR', 'águas de moura': 'AGM', 'alvaladense': 'ALV', 'alcacerense': 'ALS', 'pinhalnovense': 'PIN', 'qt.ª conde': 'QTC', 'quinta do conde': 'QTC', 'vinhense': 'VIN', 'almada': 'ALM', 'desp. fabril': 'FAB', 'des. fabril': 'FAB', 'fabril': 'FAB', 'banheirense': 'BAN', 'beira mar': 'BMA', 'beira mar de almada': 'BMA', 'beira mar almada': 'BMA', 'b. mar almada': 'BMA', 'arrentela': 'ARR', 'sc moitense': 'SCM', 'zambujalense': 'ZAM', 'trafaria': 'TRA', 'cri': 'CRI', 'paio pires': 'PAI'})}
P={p['id']:p for p in json.load(open(os.path.join(R,'base','provas.json'),encoding='utf-8'))}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read()
def base(i,n): return json.load(open(os.path.join(R,'base',P[i]['pasta'],n+'.json'),encoding='utf-8'))
fim=int(sys.argv[sys.argv.index('--teste')+1]) if '--teste' in sys.argv else None
novos=[];not_=[]
for etq,ids,A in DIV.values():
    nm=lambda s:A.get(re.sub(r'\s+',' ',re.sub('[“”"]','',s)).strip().lower())
    J=[dict(e,prova=i) for i in ids for e in base(i,'jogos')]; prova={t:i for i in ids for t in base(i,'clubes')}
    CAL=[x for i in ids for x in base(i,'calendario')]
    tem={(e['casa'],e['fora']) for e in J if e['j']!=fim and not e.get('sem_ficha')}; cal={(x['casa'],x['fora']):x for x in CAL+[e for e in J if e['j']==fim or e.get('sem_ficha')]}
    ent={}
    for l in etq:
        try: L=json.loads(get(FEED%urllib.parse.quote(l)))['feed'].get('entry',[])
        except Exception as x: print('FALHOU A ETIQUETA',l,x); continue
        for e in L: ent[e['link'][-1]['href']]=e
    for url,e in ent.items():
        T=e['title']['$t']; pub=e['published']['$t'][:16]; c=e['content']['$t']
        if pub<'2026-09-15': continue
        m=re.search(r'»»\s*(.+?)\s*(\d+)\s+(\D+?)\s*(\d+)\s*$',T)
        if m:
            h,a=nm(m[1]),nm(m[3])
            if not h or not a: print('NOME DESCONHECIDO:',T,url); continue
            if (h,a) in tem: continue
            x=cal.get((h,a)) or cal.get((a,h)); fs=[]
            im=list(dict.fromkeys(re.sub(r'/s\d+[^/]*/','/s1600/',u) for u in re.findall(r'<img[^>]+?src="(https://blogger[^"]+)"',c)))
            for i,u in enumerate(im):
                f=os.path.join(W,f'{h}-{a}-{i}.png'); open(f,'wb').write(get(u)); fs.append(f)
            novos.append(dict(prova=prova.get(h),j=x and x['j'],data=x and x['data'],casa=h,fora=a,golos=[int(m[2]),int(m[4])],publicado=pub,fonte=url,imagens=fs))
        else: not_.append((pub,T.strip(),url,re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',c)))[:4000]))
not_.sort(reverse=True)
json.dump(novos,open(os.path.join(W,'novos.json'),'w'),ensure_ascii=False,indent=1)
json.dump(not_,open(os.path.join(W,'noticias.json'),'w'),ensure_ascii=False,indent=1)
print(len(novos),'jogos novos:'); [print(' [%s] J%s %s %d-%d %s (publicado %s), %d imagens'%(x['prova'],x['j'],x['casa'],*x['golos'],x['fora'],x['publicado'],len(x['imagens']))) for x in novos]
print('notícias recentes:'); [print(' ',n[0],n[1]) for n in not_[:40]]
