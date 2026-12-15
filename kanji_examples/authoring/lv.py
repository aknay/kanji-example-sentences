import yaml,glob,re,functools
from fugashi import Tagger
T=Tagger()
R={'N5':5,'N4':4,'N3':3,'N2':2,'N1':1}
L={}
for f in glob.glob('assets/split_jlpt_files/N*.yaml'):
    for v in yaml.load(open(f),Loader=yaml.CSafeLoader).values():
        r=R[v['jisho_info']['jlpt_level']]; L[v['kanji']]=max(L.get(v['kanji'],0),r)
HK=re.compile('[一-鿿]')
def toks(s): return [(w.surface,w.feature.lemma or w.surface,w.feature.orthBase or w.surface,w.feature.pos1) for w in T(s)]
def flags(s,level):
    """kanji words above the given level (5/4); level 0 = not in any list"""
    out=[]
    for surf,lem,ob,pos in toks(s):
        if not HK.search(surf): continue
        l=max(L.get(ob,0),L.get(lem,0),L.get(surf,0))
        if l<level and not(len(surf)==1 and l==0 and False): out.append(f'{ob}{l or "?"}')
    return out
