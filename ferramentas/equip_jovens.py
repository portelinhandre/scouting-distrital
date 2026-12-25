"""Equipamentos da equipa principal para os escalões jovens (base/equipamentos_jovens.json).
"usa" liga a sigla de cada escalão ao clube: a mesma sigla pode ser de clubes diferentes (LEI, EST, MAR)."""
import json,os
_B=json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'base/equipamentos_jovens.json'),encoding='utf-8'))
def eqj(escalao,t):
    k=_B['usa'][escalao].get(t)
    return dict(_B['clubes'][k]) if k else {}
