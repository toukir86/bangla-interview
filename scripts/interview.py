"""Local interview draft. No network calls or transcript logging."""
import argparse, csv, os, re
from pathlib import Path
os.environ["HF_HUB_OFFLINE"]="1"
os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"

fields="turn speaker start end source translation flags status reviewer_notes".split()
labels=re.compile(r'^\s*(?:[-#>]+\s*)?[*_]*(Interviewer|Participant|Respondent|Moderator|I|R|P|সাক্ষাৎকারগ্রহীতা|সাক্ষাৎকার গ্রহণকারী|প্রশ্নকারী|উত্তরদাতা|অংশগ্রহণকারী|প্রশ্ন|উত্তর)\s*([0-9০-৯]*)[*_]*\s*[:ঃ]\s*[*_]*\s*(.*)$',re.I)
def turns(text):
    speaker='UNKNOWN'
    lines=[]
    for line in text.splitlines():
        m=labels.match(line)
        if m or not line.strip():
            if lines:
                yield speaker,'\n'.join(lines)
            speaker='UNKNOWN'
            lines=[]
            if m:
                speaker=m[1]+m[2]
                if m[3]: lines.append(m[3])
        else: lines.append(line)
    if lines: yield speaker,'\n'.join(lines)

def stamp(t):
    n=round(t*1000)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02}.{n%1000:03}'

def safe(s):
    return "'"+s if s.lstrip().startswith(('=','+','-','@')) else s

def row(i,speaker,source,en='',start='',end='',flags=None):
    marks=list(flags or [])
    if speaker=='UNKNOWN': marks.append('check speaker')
    if source and not en: marks.append('translation pending')
    if re.search(r'\d',source): marks.append('verify numbers')
    if re.search(r'[\u0980-\u09ff]',source) and re.search('[a-zA-Z]',source): marks.append('mixed script')
    return [f'T{i:05}',speaker,start,end,safe(source),safe(en),' | '.join(marks),'UNREVIEWED','']

def translation_gate(text,flags,duration):
    if '\ufffd' in text: return 'invalid decoding'
    if not re.search(r'[অ-হড়ঢ়য়]',text):
        return 'no Bangla letters detected'
    if 'uncertain speech' in flags or 'overlap or speaker transition' in flags or 'check word alignment' in flags or 'insufficient voice coverage' in flags:
        return 'uncertain audio or alignment'
    if duration<1: return 'short fragment'
    return ''

def audio_rows(path,model,translator,speaker_dir=None,count=-1,threshold=.5,tiny=None):
    from faster_whisper.audio import decode_audio
    from speakers import diarize
    from asr_bn import recognize
    samples=decode_audio(str(path),sampling_rate=16000)
    if speaker_dir:
        spans=list(diarize(samples,speaker_dir,count,threshold))
    else:
        from faster_whisper.vad import get_speech_timestamps
        spans=[(v['start']/16000,v['end']/16000,'UNKNOWN') for v in get_speech_timestamps(samples)]
    if tiny:
        import numpy as np
        from tiny_bn import tiny_texts,compare
        from asr_bn import intervals
        clips=(np.pad(samples[int(a*16000):int(b*16000)],(3200,6000)) for a,b,_,_ in intervals(spans))
        alternatives=iter(list(tiny_texts(clips,tiny)))
    for i,(start,end,label,text,flags) in enumerate(recognize(samples,model,spans),1):
        en=''
        reason=translation_gate(text,flags,end-start)
        if reason: flags.append(reason)
        elif translator:
            en,why=translator.translate(text)
            flags.append(why)
        extra=[]
        if tiny:
            alt=next(alternatives)
            flags.append(compare(text,alt))
            extra=[safe(alt)]
        yield row(i,label,text,en,stamp(start),stamp(end),flags)+extra

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--model',type=Path,help='Local multilingual faster-whisper directory')
    ap.add_argument('--english',action='store_true',help='Translate Bengali drafts to English')
    ap.add_argument('--diarize',type=Path,help='Folder with segment.onnx and voice.onnx')
    ap.add_argument('--speakers',type=int,help='Known number of voices, otherwise estimated')
    ap.add_argument('--threshold',type=float,default=.5,help='Clustering threshold for automatic count')
    ap.add_argument('--timeline',action='store_true',help='Speaker intervals only, without speech recognition')
    ap.add_argument('--translation-model',type=Path,help='Local NLLB directory for noncommercial research')
    ap.add_argument('--tiny-check',type=Path,help='Offline TinyASR Bengali model folder for a second reading')
    a=ap.parse_args()
    if a.tiny_check and (a.timeline or a.input.suffix.lower() in ('.txt','.md')):
        ap.error('TinyASR comparison requires speech transcription.')
    translator=None
    if a.english:
        if not a.translation_model or not (a.translation_model/'model.bin').is_file():
            ap.error('Supply --translation-model for offline English drafts.')
        from translate_bn import Translator
        translator=Translator(a.translation_model.resolve())
    if a.timeline and (not a.diarize or a.english): ap.error('Timeline requires --diarize and excludes --english.')
    if a.speakers is not None and (a.speakers<1 or not a.diarize): ap.error('Use a positive speaker count with --diarize.')
    if not 0<a.threshold<1: ap.error('Threshold must be between 0 and 1.')
    if not a.input.is_file() or a.output.suffix.lower()!='.csv' or a.output.exists():
        ap.error('Supply an existing input and a new CSV output path.')
    if a.output.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        ap.error('Keep research material outside the skill directory.')
    if a.input.suffix.lower() in ('.md','.txt'):
        if a.diarize: ap.error('Voice labels require audio.')
        rows=[]
        for i,(speaker,text) in enumerate(turns(a.input.read_text(encoding='utf-8-sig')),1):
            en,flag=translator.translate(text) if translator else ('','')
            rows.append(row(i,speaker,text,en,flags=[flag] if flag else []))
    elif a.timeline:
        from faster_whisper.audio import decode_audio
        from speakers import diarize
        spans=diarize(decode_audio(str(a.input),sampling_rate=16000),a.diarize,a.speakers or -1,a.threshold)
        rows=[row(i,label,'','',stamp(start),stamp(end),['speaker timeline only','verify voice']) for i,(start,end,label) in enumerate(spans,1)]
    else:
        if not a.model or not all((a.model/f).is_file() for f in ('model.bin','tokenizer.json','config.json')):
            ap.error('Supply a complete local multilingual model directory.')
        from faster_whisper import WhisperModel
        model=WhisperModel(str(a.model.resolve()),device='cpu',cpu_threads=4,compute_type='int8',local_files_only=True)
        rows=list(audio_rows(a.input,model,translator,a.diarize,a.speakers or -1,a.threshold,a.tiny_check))
    if not rows: ap.error('No segments found. No CSV created.')
    with a.output.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(fields+(['tinyasr_bn'] if a.tiny_check else []))
        w.writerows(rows)
    print(len(rows),'draft rows. Review locally before use.')
if __name__=='__main__':
    main()
