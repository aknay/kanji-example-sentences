"""N3 mode of build.py: apply src/N3fix_*.txt to N3_part1/N3_part2 and tidy every other sentence.

    <id>:<i>|<japanese>/<english>    replace sample i ("/english" alone changes only the English)
    <id>:+|<japanese>/<english>      add a sample
    M|<id>|meaning; meaning          replace simple_meaning
Sentences that are already consistent keep their furigana and hiragana untouched.
"""
import re,glob,yaml,collections
PATHS=[f'assets/split_jlpt_files/N3_part{i}.yaml' for i in(1,2)]
KJ='[一-鿿々]'
strip=lambda r:re.sub('<rt>.*?</rt>|</?ruby>','',r)
def reading(r): return re.sub('<ruby>.*?<rt>(.*?)</rt></ruby>',r'\1',r)
def tidy(t):
    t=strip(t) if '<ruby>' in t else t
    t=re.sub(r'(?<=[^\x00-\x7f])\s+|\s+(?=[^\x00-\x7f])','',t.strip()).replace('>','').replace('閒','間')
    t=t.replace('?','？').replace('!','！')
    return t if re.search('[。？]$',t) else re.sub('[！、.]*$','',t)+'。'
def english(t):
    t=re.sub(r'\s*\(\w+[ai]ble\)','',t.strip())
    return t
def run(g):
    H=g['H'];parse,kana,ruby,whole,target,core,flags=[g[x] for x in('parse','kana','ruby','whole','target','core','flags')]
    norm=lambda x:re.sub(r'[\s、。？！?!・「」—ー,]','',H(x))
    docs=[yaml.load(open(p),Loader=yaml.CSafeLoader) for p in PATHS]
    d={};
    for doc in docs:
        for k in doc:
            d[k]=doc[k]=d.get(k,doc[k]) # a few ids are in both files
    fix={};errs=[];mean={};nsame=nregen=nnew=0;fl=collections.Counter();flr=[]
    for f in sorted(glob.glob(g['S']+'/src/N3fix_*.txt')):
        for line in open(f):
            line=line.rstrip('\n')
            if not line: continue
            if line.startswith('M|'): _,k,m=line.split('|');mean[k]=dict(enumerate(m.split('; ')));assert k in d,k;continue
            kk,x=line.split('|',1);k,i=kk.split(':');jp,en=x.split('/',1)
            if k not in d: errs.append('unknown '+line);continue
            if i=='+':
                if any(s['english']==en for s in d[k]['samples'].values()): continue # already added
                i=len(d[k]['samples'])
                while (k,i) in fix: i+=1
            i=int(i)
            if (k,i) in fix: errs.append('twice '+line)
            if i>len(d[k]['samples'])+1: errs.append('index '+line)
            fix[k,i]=(jp,en)
    diffs=[];nor=[]
    for k,v in d.items():
        if k in mean: v['simple_meaning']=mean[k]
        tg=target(v['kanji'],v['hiragana'])
        ss=v['samples']
        for i in sorted(set(ss)|{j for kk,j in fix if kk==k}):
            o=ss.get(i);jp,en=fix.get((k,i),('',''))
            src=jp or tidy(o['kanji']);en=english(en or o['english'])
            try: plain,out=parse(src)
            except Exception as e: errs.append(f'{k}:{i} {src} {e}');continue
            keep=False
            if not jp:
                r=tidy_ruby=re.sub(r'\s+(?![^<]*>)','',o['ruby'])
                keep=(o['kanji']==plain and strip(o['ruby'])==plain and not re.search(KJ,re.sub('<ruby>.*?</ruby>','',o['ruby']))
                      and all(re.search(KJ,a) and not re.search(KJ,b) for a,b in re.findall('<ruby>(.*?)<rt>(.*?)</rt>',o['ruby']))
                      and norm(reading(o['ruby']))==norm(o['hiragana']) and re.search('[。？]$',o['hiragana'].strip()))
                if not re.search(KJ,o['hiragana']) and norm(kana(out))!=norm(o['hiragana']): diffs.append((k,i,bool(keep),plain,norm(kana(out)),norm(o['hiragana'])))
                elif keep and norm(kana(out))!=norm(reading(o['ruby'])): diffs.append((k,i,'rt',plain,norm(kana(out)),norm(reading(o['ruby']))))
            if keep: nsame+=1; ss[i]=dict(o,english=en)
            else:
                _,ok=whole(out,tg)
                if not ok and '[' not in src: # target word misread: force its reading
                    plain,out=parse(src.replace(tg[0],f'[{tg[0]}:{tg[1]}]'));print('forced',k,v['kanji'],plain)
                hk=kana(out);out,ok=whole(out,tg)
                if not ok: nor.append(f'{k}:{i} {v["kanji"]}/{v["hiragana"]} {ruby(out)}')
                if jp: nnew+=1
                else: nregen+=1
                ss[i]=dict(english=en,hiragana=hk,kanji=plain,ruby=ruby(out))
                q=flags(plain,3) if jp else []
                if q: fl.update(q);flr.append((k,plain,q))
            if core(v['kanji']) not in plain: errs.append(f'{k}:{i} {v["kanji"]} not in {plain}')
            if tg and H(tg[1]) not in norm(ss[i]['hiragana']): nor.append(f'READ {k}:{i} {v["kanji"]}/{v["hiragana"]} {ss[i]["hiragana"]}')
        if len(ss)<3: errs.append(f'{k} {v["kanji"]} only {len(ss)}')
        if len({s['kanji'] for s in ss.values()})<len(ss): errs.append(f'dup {k}')
        if not any(v['kanji'] in s['kanji'] for s in ss.values()): errs.append(f'no dictionary form {k} {v["kanji"]}: '+' '.join(s['kanji'] for s in ss.values()))
    print('same',nsame,'regenerated',nregen,'replaced',nnew)
    print('ERRORS',len(errs));print('\n'.join(errs))
    print('TARGET RUBY',len(nor));print('\n'.join(nor))
    if g['pairs']:
        print('READING DIFFS',len(diffs))
        for x in diffs: print(*x)
        print('ABOVE N3',fl.most_common(200))
    if g['write'] and not errs:
        for p,doc in zip(PATHS,docs):
            with open(p,'w') as f: yaml.dump(doc,f,allow_unicode=True)
        print('WROTE')
