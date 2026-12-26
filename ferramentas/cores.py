# Cores das equipas jovens: as do mesmo clube noutra prova ou, sem elas, as do emblema. Escreve cores.json {sigla:[cor,cor2]}.
# Correr depois de sub*.py, a partir da pasta do site. São cores do visual da página, não do equipamento.
import json,re,unicodedata,colorsys,os
from PIL import Image
n=lambda s:re.sub(r'( (b|2015|1925))+$','',re.sub(r'^(sl|sc|cd|cf) ','',unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()))
hx=lambda c:'#%02x%02x%02x'%tuple(round(v) for v in c);rg=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
def lum(c):
    f=lambda v:v/12.92 if v<=.03928 else ((v+.055)/1.055)**2.4
    r,g,b=[f(v/255) for v in c];return .2126*r+.7152*g+.0722*b
def ct(a,b): x,y=sorted((lum(a),lum(b)));return (y+.05)/(x+.05)
def escuro(c):
    while ct(c,(255,255,255))<6.5: c=tuple(v*.94 for v in c)
    return c
def dominantes(f):
    im=Image.open(f).convert('RGBA');im.thumbnail((120,120));B={}
    for r,g,b,a in im.get_flattened_data():
        if a<200: continue
        h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
        k='branco' if s<.18 and v>.75 else 'preto' if v<.2 else 'cinza' if s<.25 else int(h*12+.5)%12
        t=B.setdefault(k,[0,0,0,0]);t[0]+=1;t[1]+=r;t[2]+=g;t[3]+=b
    tot=sum(t[0] for t in B.values()) or 1
    return [(k,t[0]/tot,tuple(v/t[0] for v in t[1:])) for k,t in sorted(B.items(),key=lambda x:-x[1][0])]
C={};Y=[]
for f in 'dados nacional feminino femjovem sub23 sub19 sub19b sub17 sub17b sub15 sub15b'.split():
    for p in json.load(open(f+'.json'))['provas']:
        for k,e in p['equipas'].items():
            if f.startswith('sub'): Y.append((k,e))
            elif e['cor']!='#0c3f48': C.setdefault(n(e['curto']),e['cor'])
R={};sem=[]
for k,e in Y:
    m=e.get('emblema');fn=f'emblemas/{m if isinstance(m,str) else k}.png';D=dominantes(fn) if m and os.path.exists(fn) else []
    cor=[d for d in D if isinstance(d[0],int) and d[1]>.05]
    c1=rg(C[n(e['curto'])]) if n(e['curto']) in C else cor[0][2] if cor else (24,28,30) if D and any(d[0]=='preto' for d in D) else None
    amar=lambda c:.055<colorsys.rgb_to_hsv(*[v/255 for v in c])[0]<.21
    if c1 and amar(c1) and ct(c1,(255,255,255))<20 and D: # amarelo, dourado ou laranja escurecidos ficam castanhos: passam a segunda cor
        o=[d for d in cor if not amar(d[2]) and d[1]>.07];pr=sum(d[1] for d in D if d[0]=='preto')
        c1=o[0][2] if o and o[0][1]>=pr else (24,28,30)
    if not c1: sem.append(k);continue
    c1=escuro(c1);h1=colorsys.rgb_to_hsv(*[v/255 for v in c1])
    c2=next((d[2] for d in cor if ct(d[2],c1)>=1.9 and (h1[1]<.2 or min(abs(colorsys.rgb_to_hsv(*[v/255 for v in d[2]])[0]-h1[0]),1-abs(colorsys.rgb_to_hsv(*[v/255 for v in d[2]])[0]-h1[0]))>.07)),None) or (255,197,61)
    R[k]=[hx(c1),hx(c2)]
json.dump(R,open('cores.json','w'),separators=(',',':'))
print(len(R),'com cor,',len(sem),'sem:',sem,len({v[0] for v in R.values()}),'cores diferentes')
