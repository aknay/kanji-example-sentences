"""Build the samples of one JLPT level from kanji_examples/authoring/src/<LEVEL>_*.txt.

Run from the repo root (needs requirements.txt):
    python kanji_examples/authoring/build.py N5           # check only
    python kanji_examples/authoring/build.py N5 --pairs   # also list every furigana reading used
    python kanji_examples/authoring/build.py N5 --write   # check, then write the YAML
    python combine_back.py                             # then refresh the combined file

Source lines:
    <id>|<japanese>/<english>|...    sentences for a word ("=0" keeps existing sample 0)
    +<id>|<japanese>/<english>       extra sentence for a word
    M|<id>|meaning; meaning          replace simple_meaning
    [kanji:reading] inside a sentence, or kanji:reading in force_<LEVEL>.txt, forces a furigana reading

N2 and N1 lines carry the meanings too: <word or id>|meaning; meaning|<japanese>/<english>|...
Words not written yet are left empty.

N3 works differently: src/N3fix_*.txt only lists corrections to the sentences in the YAML, see n3.py.

Nothing is written while there are errors (wrong reading of the target word, target or its
dictionary form missing, fewer than 3 sentences). Words above the level are only reported.
"""
import sys,re,yaml,collections,glob
S=sys.path[0]
import lv
from lv import T,flags,HK
from pathlib import Path
import jaconv
level=sys.argv[1]; num={'N5':5,'N4':4,'N3':3,'N2':2,'N1':1}[level]
write='--write' in sys.argv; pairs='--pairs' in sys.argv
PATHS=sorted(p for p in glob.glob(f'assets/split_jlpt_files/{level}*.yaml')) if level!='N3' else []
DOCS=[yaml.load(open(p),Loader=yaml.CSafeLoader) for p in PATHS]
d={k:v for doc in DOCS for k,v in doc.items()}
FORCE=dict(x.split(':') for x in '''一人:ひとり 二人:ふたり 一つ:ひとつ 二つ:ふたつ 三つ:みっつ 四つ:よっつ 五つ:いつつ 六つ:むっつ 七つ:ななつ 八つ:やっつ 九つ:ここのつ
一日:いちにち 今日:きょう 明日:あした 昨日:きのう 一昨日:おととい 一昨年:おととし 明後日:あさって 今年:ことし 今朝:けさ 大人:おとな 上手:じょうず 下手:へた 友達:ともだち 果物:くだもの 八百屋:やおや 時計:とけい 風邪:かぜ
私:わたし 何時:なんじ 何人:なんにん 何曜日:なんようび 何歳:なんさい 何番:なんばん 何と言:なんとい 何ですか:なんですか 何の:なんの 何が:なにが 何を:なにを 何か:なにか 何も:なにも 何で:なんで 何度:なんど 何回:なんかい 何年:なんねん 何でも:なんでも 何をし:なにをし
九時:くじ 四時:よじ 七時:しちじ 四人:よにん 九人:くにん 七月:しちがつ 四月:しがつ 九月:くがつ 三百:さんびゃく 日本語:にほんご 日本人:にほんじん 日本:にほん 毎年:まいとし 一冊:いっさつ 一杯:いっぱい 一本:いっぽん 二本:にほん 三本:さんぼん 二十歳:はたち 十人:じゅうにん 十月:じゅうがつ 十時:じゅうじ 十日:とおか 十歳:じゅっさい 六歳:ろくさい 十分:じゅっぷん 三十分:さんじゅっぷん 二十分:にじゅっぷん 五分:ごふん 五日:いつか 三日:みっか 一週間:いっしゅうかん 一か月:いっかげつ 六人:ろくにん 八人:はちにん 七人:しちにん 五人:ごにん 三人:さんにん 百人:ひゃくにん 千人:せんにん 二万人:にまんにん 三枚:さんまい 一番:いちばん 一階:いっかい 二階:にかい 三階:さんがい 二冊:にさつ 三冊:さんさつ 四冊:よんさつ 五冊:ごさつ 二匹:にひき 三回:さんかい 一回:いっかい 千円:せんえん 一万円:いちまんえん 五万円:ごまんえん 百円:ひゃくえん 二百円:にひゃくえん 五百円:ごひゃくえん 九時半:くじはん 千年:せんねん 三年:さんねん 二年:にねん 一時間半:いちじかんはん 一時間:いちじかん 八時間:はちじかん 三時間:さんじかん 一ページ:いちぺーじ 一から十まで:いちからじゅうまで
お兄さん:おにいさん お姉さん:おねえさん お父さん:おとうさん お母さん:おかあさん お腹:おなか お金:おかね 父:ちち 母:はは 兄:あに 姉:あね 弟:おとうと 妹:いもうと 家族:かぞく 家庭:かてい 両親:りょうしん 家内:かない 家事:かじ 田中:たなか 夕べ:ゆうべ 夕方:ゆうがた 良い:よい 良く:よく 開き:あき 開いて:あいて 開く:あく 入口:いりぐち 出口:でぐち 辛:から 冷たい:つめたい 風:かぜ 空が:そらが 空を:そらを 中:なか 上着:うわぎ 背広:せびろ 立派:りっぱ 零度:れいど 零時:れいじ 零点:れいてん 大勢:おおぜい 側に:そばに 側の:そばの 十分に:じゅうぶんに 喫茶店:きっさてん 晩御飯:ばんごはん 牛肉:ぎゅうにく 豚肉:ぶたにく 外国:がいこく 外:そと 他:ほか 角:かど 後で:あとで 後ろ:うしろ 方:かた 二月:にがつ 三月:さんがつ 六月:ろくがつ 八月:はちがつ 五月:ごがつ 来月:らいげつ 先月:せんげつ 今月:こんげつ 毎月:まいつき 一月:いちがつ 十二月:じゅうにがつ 再来年:さらいねん 一緒:いっしょ 椅子:いす 皆さん:みなさん 嫌い:きらい 嫌です:いやです 嫌な:いやな 家:いえ 物:もの 眼鏡:めがね 京都:きょうと 東京:とうきょう 大阪:おおさか 北海道:ほっかいどう 市民:しみん 年が:としが 年で:としで 年で:としで'''.split())
extra=Path(f'{S}/force_{level}.txt')
if num<=3:
    for x in '家 方 中 外 角'.split(): FORCE.pop(x,None)
    FORCE.update(x.split(':') for l in ['N4','N3','N2'] if l!=level for x in Path(f'{S}/force_{l}.txt').read_text().split())
if extra.exists(): FORCE.update(x.split(':') for x in extra.read_text().split())
KEYS=sorted(FORCE,key=len,reverse=True)
H=jaconv.kata2hira
def align(sf,rd):
    """split surface/reading into (text, rt|None) parts using the kana in the surface as anchors"""
    segs=re.findall(r'[一-鿿々ヶ]+|[^一-鿿々ヶ]+',sf)
    if len(segs)==1: return [(sf,rd if HK.search(sf) else None)]
    pat=''.join('(.+?)' if HK.search(x) else f'({re.escape(H(x))})' for x in segs)
    m=re.fullmatch(pat,H(rd))
    if not m: raise ValueError(f'align {sf} {rd}')
    return [(x,m.group(i+1) if HK.search(x) else None) for i,x in enumerate(segs)]
def has(c): return bool(HK.search(c))
def parse(txt):
    """-> list of (surface, rt|None) and plain text"""
    forced=[];plain='';i=0;bound=None
    while i<len(txt):
        m=re.match(r'\[([^:\]]+):([^\]]+)\]',txt[i:])
        if m: forced.append((len(plain),m[1],m[2]));plain+=m[1];i+=m.end()
        else: plain+=txt[i];i+=1
    taken=[False]*len(plain)
    for p,s,r in forced:
        for j in range(p,p+len(s)): taken[j]=True
    st=set();q=0
    for w in T(plain): st.add(q);q+=len(w.surface)
    for k in KEYS:
        for m in re.finditer(re.escape(k),plain):
            a,b=m.span()
            if any(taken[a:b]): continue
            # never cut a longer kanji compound
            if a and has(plain[a-1]) and has(plain[a]) and a not in st and not taken[a-1]: continue
            if b<len(plain) and has(plain[b]) and has(plain[b-1]) and b not in st and not taken[b] and plain[b] not in '映自': continue
            forced.append((a,k,FORCE[k]))
            for j in range(a,b): taken[j]=True
    fm={p:(s,r) for p,s,r in forced}
    toks=[];pos=0
    for w in T(plain):
        toks.append((pos,w.surface,w));pos+=len(w.surface)
    parts=[];skip=0;pos=0
    # boundaries: forced spans override; tokens overlapping them are re-read char-wise
    cover={}
    for p,s,r in forced:
        for j in range(p,p+len(s)): cover[j]=p
    for p,sf,w in toks:
        idx=[p+j for j in range(len(sf))]
        if not any(j in cover for j in idx):
            rd=H(w.feature.kana or sf) if has(sf) else None
            parts+= [(p,x) for x in align(sf,rd)] if has(sf) else [(p,(sf,None))]
            continue
        j=0
        while j<len(sf):
            q=p+j
            if q in cover:
                if q in fm:
                    s,r=fm[q]; parts+=[(q,x) for x in align(s,r)]
                j+=1
            else:
                k=j
                while k<len(sf) and (p+k) not in cover: k+=1
                rest=sf[j:k]
                if has(rest):
                    tt=list(T(rest)); 
                    for t in tt: parts+=[(q,x) for x in align(t.surface,H(t.feature.kana or t.surface))]
                else: parts.append((q,(rest,None)))
                j=k
    out=[x for _,x in parts]
    assert ''.join(x for x,_ in out)==plain,(plain,out)
    return plain,out
def target(kanji,hira):
    """same rule as tests/helpers.py: (kanji part, reading) of an entry, or None"""
    a,b=kanji,hira
    while a and b and a[0]==b[0]: a,b=a[1:],b[1:]
    while a and b and a[-1]==b[-1]: a,b=a[:-1],b[:-1]
    return (a,b) if a and b and re.fullmatch('[一-鿿]+',a) else None
def whole(out,tg):
    """put the target word of the entry in one ruby tag of its own; -> (parts, ok)"""
    if not tg: return out,True
    K,R=tg
    if (K,R) in out: return out,True
    i=0
    while i<len(out):
        if not out[i][1]: i+=1;continue
        j=i
        while j<len(out) and out[j][1]: j+=1
        run=out[i:j]
        for x in range(len(run)):
            for y in range(x+1,len(run)+1):
                s=''.join(a for a,_ in run[x:y]);r=''.join(b for _,b in run[x:y])
                if s==K and r==R: new=[(K,R)]
                elif s.startswith(K) and r.startswith(R) and len(s)>len(K) and len(r)>len(R): new=[(K,R),(s[len(K):],r[len(R):])]
                elif s.endswith(K) and r.endswith(R) and len(s)>len(K) and len(r)>len(R): new=[(s[:-len(K)],r[:-len(R)]),(K,R)]
                else: continue
                return out[:i]+run[:x]+new+run[y:]+out[j:],True
        i=j
    return out,False
def ruby(out): return ''.join(f'<ruby>{s}<rt>{r}</rt></ruby>' if r else s for s,r in out)
def kana(out):
    """hiragana sentence, spaced by phrase"""
    plain=''.join(s for s,_ in out)
    # reading char map
    spans=[];p=0
    for s,r in out: spans.append((p,p+len(s),r or s,bool(r)));p+=len(s)
    starts=set();pos=0;prev=None
    for w in T(plain):
        f=w.feature
        dep=f.pos1 in('助詞','助動詞','補助記号','接尾辞') or (prev is not None and (prev.pos1 in('接頭辞',) or (f.pos1=='動詞' and f.pos2=='非自立可能' and (prev.lemma in('て','する') or prev.pos1 in ('動詞',) or (prev.pos1=='名詞' and f.lemma=='為る'))) or (f.pos1=='形容詞' and f.pos2=='非自立可能' and prev.pos1 in('助動詞','動詞')) or (f.pos1=='名詞' and prev.pos1=='名詞' and prev.pos3!='副詞可能') ))
        if not dep and pos: starts.add(pos)
        pos+=len(w.surface);prev=f
    res=''
    for a,b,r,isr in spans:
        if isr:
            if a in starts and res and res[-1] not in ' 、。「': res+=' '
            res+=r
        else:
            for j in range(a,b):
                if j in starts and res and res[-1] not in ' 、。「': res+=' '
                res+=plain[j]
    return res.replace('、','、 ').replace('  ',' ').strip()
def core(w):
    return re.sub(r'^[ぁ-ゖ]+|[ぁ-ゖ]+$','',w)
if level=='N3':
    import n3; n3.run(globals()); sys.exit()
byword=collections.defaultdict(list)
for k,v in d.items(): byword[v['kanji']].append(k)
seen={};errs=[];fl=collections.Counter();flrows=[];pc=collections.defaultdict(list);new={}
for f in sorted(glob.glob(f'{S}/src/{level}_*.txt')):
    for ln,line in enumerate(open(f),1):
        line=line.rstrip('\n')
        if not line: continue
        c=line.split('|')
        if c[0]=='M':
            assert c[1] in d,line
            new.setdefault('M',{})[c[1]]=c[2].split('; ');continue
        if num<3 and not c[0].startswith('+'): # N2/N1: <word or id>|meaning; meaning|jp/en|...
            ids=[c[0]] if c[0] in d else byword[c[0]]
            if len(ids)!=1: errs.append(f'word {c[0]} matches {ids}');continue
            c[0]=ids[0];new.setdefault('M',{})[c[0]]=c.pop(1).split('; ')
        add=c[0].startswith('+');k=c[0].lstrip('+')
        if k not in d: errs.append(f'unknown id {line[:40]}');continue
        if k in seen and not add: errs.append(f'duplicate id {k}')
        seen[k]=1;v=d[k];ss=new.get(k,{}) if add else {}
        for i,x in enumerate(c[1:],len(ss)):
            if x.startswith('='):
                o=v['samples'][int(x[1:])];jp,en=o['kanji'],o['english']
            else:
                if x.count('/')!=1: errs.append(f'format {line}');continue
                jp,en=x.split('/')
            try: plain,out=parse(jp)
            except Exception as e: errs.append(f'{k} {jp} {e}');continue
            hk=kana(out)
            out,ok=whole(out,target(v['kanji'],v['hiragana']))
            if not ok: errs.append(f'RUBY {k} {v["kanji"]}/{v["hiragana"]}: {ruby(out)}')
            if core(v['kanji']) not in plain: errs.append(f'{k} {v["kanji"]} not in {plain}')
            stem=v['hiragana']; trail=len(v['kanji'])-len(re.sub('[ぁ-ゖ]+$','',v['kanji']))
            stem=stem[:len(stem)-trail] if trail else stem
            h2=H(hk.replace(' ',''))
            if H(stem) not in h2 and not v['kanji'].endswith('来る'): errs.append(f'READING {v["kanji"]}/{v["hiragana"]}: {jp} -> {hk}')
            g=[q for q in flags(plain,num)]
            if g: fl.update(g);flrows.append((plain,g))
            for s,r in out:
                if r: pc[(s,r)].append(plain)
            ss[i]=dict(english=en,hiragana=hk,kanji=plain,ruby=ruby(out))
        if len(ss)<3: errs.append(f'{k} only {len(ss)}')
        if len({x['kanji'] for x in ss.values()})<len(ss): errs.append(f'dup sentence {k}')
        new[k]=ss
for k,ss in new.items():
    if k!='M' and not any(d[k]['kanji'] in x['kanji'] for x in ss.values()): errs.append(f'no dictionary form {k} '+d[k]['kanji'])
print('missing ids:',[(k,d[k]['kanji']) for k in d if k not in seen][:30])
print('ERRORS',len(errs));print('\n'.join(errs))
print('above-level tokens',len(flrows));print(fl.most_common(150))
if pairs:
    by=collections.defaultdict(list)
    for (s,r),l in pc.items(): by[s].append((r,l))
    print('MULTI');
    for s,l in by.items():
        if len(l)>1: print(s,[(r,x[:2]) for r,x in l])
    print('ALL',' '.join(f'{s}:{l[0][0]}' for s,l in by.items() if len(l)==1))
if write and not errs:
    for k,ss in new.items():
        if k=='M':
            for kk,m in ss.items(): d[kk]['simple_meaning']=dict(enumerate(m))
        else: d[k]['samples']=ss
    for p,doc in zip(PATHS,DOCS):
        with open(p,'w') as f: yaml.dump(doc,f,allow_unicode=True)
    print('WROTE',*PATHS)
