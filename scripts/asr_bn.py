"""Local, turn-based Bengali ASR for already separated intervals."""
import re

def intervals(spans):
    last=0
    for i,(a,b,label) in enumerate(spans):
        overlap=a<last or (i+1<len(spans) and spans[i+1][0]<b)
        last=max(last,b)
        while b>a:
            end=min(a+9,b)
            flags=['verify audio','verify speaker and boundaries']
            if overlap:
                flags.append('overlap or speaker transition')
            if end<b or end-a<1: flags.append('check split or brief turn')
            yield a,end,('UNKNOWN' if overlap else label),flags
            a=end

def recognize(samples,model,spans):
    import numpy as np
    from faster_whisper.audio import pad_or_trim
    from faster_whisper.tokenizer import Tokenizer
    tok=Tokenizer(model.hf_tokenizer,True,task='transcribe',language='bn')
    prompt=model.get_prompt(tok,previous_tokens=[],without_timestamps=True)
    turns=list(intervals(spans))
    for j in range(0,len(turns),4):
        batch=turns[j:j+4]
        clips=[samples[int(a*16000):int(b*16000)] for a,b,_,_ in batch]
        features=np.stack([pad_or_trim(model.feature_extractor(np.pad(y,(3200,6000)))) for y in clips])
        results=model.model.generate(model.encode(features),[prompt for _ in batch],beam_size=1,
            max_length=340,return_scores=True,return_no_speech_prob=True,suppress_tokens=[-1])
        for (a,b,label,flags),res in zip(batch,results):
            ids=res.sequences_ids[0]
            text=tok.decode(ids).strip()
            if res.scores[0]<-1 or res.no_speech_prob>.55 or len(ids)>=330 or not text:
                flags.append('uncertain speech')
            if re.search(r'(.{5,}?)\1{2,}',text) or '\ufffd' in text:
                flags.append('uncertain speech')
            yield a,b,label,text,flags
