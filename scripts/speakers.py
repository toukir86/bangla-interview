"""Offline recording-local voice labels. Never persist speaker embeddings."""
from pathlib import Path

def diarize(samples, directory, count=-1, threshold=0.5):
    import sherpa_onnx as so
    folder=Path(directory)
    seg,voice=folder/'segment.onnx',folder/'voice.onnx'
    if not all(f.is_file() for f in (seg,voice)):
        raise ValueError('Expected segment.onnx and voice.onnx in the speaker model folder')
    config=so.OfflineSpeakerDiarizationConfig(
        segmentation=so.OfflineSpeakerSegmentationModelConfig(
            pyannote=so.OfflineSpeakerSegmentationPyannoteModelConfig(model=str(seg))),
        embedding=so.SpeakerEmbeddingExtractorConfig(model=str(voice)),
        clustering=so.FastClusteringConfig(num_clusters=count,threshold=threshold),
        min_duration_on=0.25,min_duration_off=0.15)
    if not config.validate():
        raise ValueError('Check speaker model configuration')
    engine=so.OfflineSpeakerDiarization(config)
    if engine.sample_rate!=16000: raise ValueError('Expected 16 kHz speaker model')
    result=engine.process(samples)
    names={}
    spans=[]
    for x in result.sort_by_start_time():
        label=names.setdefault(x.speaker, f'SPK{len(names)+1:02}')
        spans.append((x.start,x.end,label))
    return spans

def parts(seg,spans):
    if spans is None:
        yield seg.start,seg.end,'UNKNOWN',seg.text.strip(),[]
        return
    words=getattr(seg,'words',None) or []
    if not words or ''.join(w.word for w in words).strip()!=seg.text.strip():
        yield seg.start,seg.end,'UNKNOWN',seg.text.strip(),['check word alignment']
        return
    nearby=[x for x in spans if x[1]>seg.start-.5 and x[0]<seg.end+.5]
    groups=[]
    for w in words:
        scores={}
        for a,b,label in nearby:
            dt=min(w.end,b)-max(w.start,a)
            if dt>0: scores[label]=scores.get(label,0)+dt
        flags=['automatic speaker - verify']
        if len(scores)>1:
            label='UNKNOWN'
            flags.append('overlap or speaker transition')
        elif not scores or max(scores.values())<.5*(w.end-w.start):
            label='UNKNOWN'
            flags.append('insufficient voice coverage')
        else: label=next(iter(scores))
        if groups and groups[-1][2]==label and groups[-1][4]==flags:
            groups[-1][1]=w.end
            groups[-1][3]+=w.word
        else: groups.append([w.start,w.end,label,w.word,flags])
    for a,b,label,text,flags in groups:
        if text.strip(): yield a,b,label,text.strip(),flags
