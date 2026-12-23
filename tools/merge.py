"""받아쓰기 합쳐 보기: v3(시각) | kotoba | 원음 → work/asr_view.txt"""
import json,os,re,collections
A=collections.defaultdict(list)
for l in open('work/asr1.tsv',encoding='utf8'):
    p=l.rstrip('\n').split('\t'); A[p[0]].append(p[3])
HAL=re.compile('ご視聴|ご清聴|チャンネル登録|次回予告|おやすみなさい。?$|最後まで')
o=open('work/asr_view.txt','w',encoding='utf8'); n=0
for f in sorted(os.listdir('work/vocals')):
    k=f[:-4]; g=lambda t:(json.load(open(f'work/asr3/{k}.{t}.json',encoding='utf8')) if os.path.exists(f'work/asr3/{k}.{t}.json') else {'segs':[],'rms':0})
    v=g('v3'); q=g('kotoba'); S=[s for s in v['segs'] if s[2] and not HAL.search(s[2])]; K=[s for s in q['segs'] if s[2] and not HAL.search(s[2])]; R=[x for x in A[k] if x and not HAL.search(x)]
    if not S and not K and not R: continue
    n+=1; o.write(f'# {k}\n')
    for s in S: o.write(f'{s[0]:.1f}-{s[1]:.1f} {s[2]}'+(f' ?{s[4]}' if s[4]<-.6 else '')+'\n')
    if K: o.write('  K '+' / '.join(s[2] for s in K)+'\n')
    if R and not S: o.write('  R '+' / '.join(R)+'\n')
print(n)
