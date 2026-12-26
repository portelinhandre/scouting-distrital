"""Equipamentos da equipa principal para os escalões jovens (base/equipamentos_jovens.json).
"usa" liga a sigla de cada escalão ao clube: a mesma sigla pode ser de clubes diferentes (LEI, EST, MAR)."""
import json,os
_B=json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'base/equipamentos_jovens.json'),encoding='utf-8'))
def eqj(escalao,t):
    k=_B['usa'][escalao].get(t)
    return dict(_B['clubes'][k]) if k else {}
# Plantéis dos Sub-19 (base/plantel_sub19.json): só nome, número e posição.
import json,os
PLANTEIS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../base/plantel_sub19.json'),encoding='utf-8'))['equipas']
def plantel(k):
    p=PLANTEIS.get(k)
    if not p: return dict(plantel=[])
    if len({n for n,_,_ in p['j']})!=len(p['j']) or any(s not in('GR','DEF','MED','AVA',None) for _,_,s in p['j']): raise SystemExit('ERRO: plantel '+k)
    return dict(plantel=[dict(nome=n,num=u,setor=s) for n,u,s in p['j']],plantel_fonte=p['fonte'],parcial=p['parcial'])
