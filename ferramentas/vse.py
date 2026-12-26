# Lê do vseprosport.ru (abre com curl) as provas femininas da FPF: tabelas, últimos resultados e próximos jogos.
# Uso: python3 ferramentas/vse.py II|III|IV        ou   python3 ferramentas/vse.py https://www.vseprosport.ru/team/...
# Só mostra; não escreve na base. Os nomes das equipas vêm em cirílico. Conferir sempre com as tabelas.
import re,html,subprocess,sys
U='https://www.vseprosport.ru/tournament/';P=dict(II='portugal-ii-divisao-women-sw-34333',III='portugal-iii-divisatildeo-feminina-sw-36823',IV='portugal-iv-divisatildeo-feminina-sw-33460')
a=sys.argv[1] if len(sys.argv)>1 else 'III';u=a if a.startswith('https://www.vseprosport.ru/') else U+P[a]
s=subprocess.run(['curl','-sL','-m','40','-A','Mozilla/5.0',u],capture_output=True,text=True).stdout
s=re.sub(r'<(script|style)[\s\S]*?</\1>','',s);t=[html.unescape(x).strip() for x in re.sub(r'<[^>]+>','\n',s).split('\n') if x.strip()]
if len(t)<50: sys.exit('página sem dados')
visto=set();i=0
while i<len(t):
    m=re.fullmatch(r'(\d\d)\.(\d\d)\.(202\d)',t[i])
    if m and i+5<len(t):
        k=i+1;h=''
        if re.fullmatch(r'\d\d:\d\d',t[k]): h=t[k];k+=1
        c,f,x,y=t[k:k+4];L=(f'{m[3]}-{m[2]}-{m[1]}',c,f)
        if (x.isdigit() and y.isdigit() or x=='—') and L not in visto: visto.add(L);print(*L,f'{x}-{y}' if x!='—' else 'por jogar '+h,sep=' | ')
    elif re.search(r'26/27(, Group|$)',t[i]) and i+10<len(t) and t[i+1]=='1':
        print('\n'+t[i]);i+=1
        while i+9<len(t) and t[i].isdigit() and re.fullmatch(r'\d+:\d+',t[i+6]): print('  ',t[i],t[i+1],'J',t[i+2],'V-E-D','-'.join(t[i+3:i+6]),'golos',t[i+6],'pts',t[i+8]);i+=9
        continue
    i+=1
