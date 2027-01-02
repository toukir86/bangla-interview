"""Recompute the regional wording table from fixed synthetic model outputs."""
from pathlib import Path
import json,unicodedata as u
from scripts.tiny_bn import compare
def norm(s):
 return ' '.join(''.join(c for c in u.normalize('NFC',s.casefold()) if u.category(c)[0]!='P').split())
def edit(a,b):
 d=list(range(len(b)+1))
 for i,x in enumerate(a):
  nd=[i+1]
  for j,y in enumerate(b): nd.append(min(nd[-1]+1,d[j+1]+1,d[j]+(x!=y)))
  d=nd
 return d[-1]
def rate(ref,hyp):
 return round(100*sum(edit(a,b) for a,b in zip(ref,hyp))/sum(map(len,ref)),1)

def summary(rows):
 a,b,c=([norm(d[k]) for d in rows] for k in ['script','whisper','tiny'])
 def stats(h):
  return [rate(a,h),rate([x.split() for x in a],[x.split() for x in h]),sum(bool(x) for x in h)]
 flags=[compare(d['whisper'],d['tiny']) for d in rows]
 return stats(b)+stats(c)+[sum('disagreement' in f for f in flags),sum('matches' in f for f in flags)]
def table(rows):
 assert len(rows)==24
 for i in range(0,24,4):
  group=rows[i:i+4]
  assert len({d['setting'] for d in group})==1
  yield group[0]['setting'],summary(group)
 yield 'Overall',summary(rows)
if __name__=='__main__':
 for name,values in table(json.loads(Path(__file__).with_name('fictional.json').read_text(encoding='utf8'))):
  print('|',name,'|',' | '.join(map(str,values)),'|')
