from pathlib import Path
from types import SimpleNamespace as Obj
import sys,zipfile
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'scripts'))
from speakers import parts
from interview import turns, safe, stamp, translation_gate
assert translation_gate('Ami',[],4)
assert translation_gate('আজ',['uncertain speech'],3)
assert not translation_gate('কাল যাব',[],2)
from tiny_bn import compare
assert 'matches' in compare('আমি আসি।','আমি আসি')
assert 'disagreement' in compare('আমি আসি','আমি আসি না')
assert 'silent' in compare('আমি আসি','')
paths=["REGIONAL.md","scripts/tiny.cjs","scripts/tiny_bn.py","scripts/asr_bn.py","scripts/translate_bn.py","SKILL.md","agents/openai.yaml","scripts/interview.py","scripts/speakers.py","references/local.md","references/field-guide.md","LICENSE.md"]
words=[Obj(start=i,end=i+1,word=w) for i,w in enumerate(['আজ',' না',' কাল',' হ্যাঁ'])]
seg=Obj(words=words,start=0,end=4,text='আজ না কাল হ্যাঁ')
out=list(parts(seg,[(0,1.6,'SPK01'),(1.5,3,'SPK02')]))
assert [x[2] for x in out]==['SPK01','UNKNOWN','SPK02','UNKNOWN']
assert ' '.join(x[3] for x in out)==seg.text
assert list(parts(seg,[]))[0][2]=='UNKNOWN'
assert list(turns('প্রশ্ন: কবে?\nP2: কাল।'))==[('প্রশ্ন','কবে?'),('P2','কাল।')]
assert safe('=3+4').startswith("'") and stamp(62.25)=='00:01:02.250'
import json
from score import table
data=json.loads((root/'fictional.json').read_text(encoding='utf8'))
report=(root/'REGIONAL.md').read_text(encoding='utf8')
for name,values in table(data):
    assert '| '+name+' | '+' | '.join(map(str,values))+' |' in report
assert len({row['audio_sha256'] for row in data})==24
print('Regional table and clip identifiers verified')
files={'bangla-interview/'+k:(root/k).read_bytes().replace(b'\r\n',b'\n') for k in paths}
archive=root/'bangla-interview.zip'
if '--build' in sys.argv:
    with zipfile.ZipFile(archive,'w') as z:
        for k,v in files.items():
            z.writestr(zipfile.ZipInfo(k),v,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(archive) as z:
    assert sorted(z.namelist())==sorted(files)
    for k,v in files.items(): assert z.read(k)==v
print('Passed speaker, overlap, Bangla text, timestamp, CSV safety and release content checks')
