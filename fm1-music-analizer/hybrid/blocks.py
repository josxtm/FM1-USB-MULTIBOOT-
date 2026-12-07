"""Experimental streaming WAV block runner with conservative boundary ownership."""
import tempfile, wave
from dataclasses import replace
from pathlib import Path

def transcribe_blocks(path, transcribe, *, core_seconds=20, overlap_seconds=2):
    """Return absolute events and block log, or raise without partial return.

    Each block has a disjoint core and context on both sides. Events are assigned
    by onset to the core; true reattacks are not merged. Notes whose endpoints
    touch an artificial boundary remain explicitly uncertain, not joined.
    """
    if core_seconds<=0 or overlap_seconds<=0: raise ValueError('positive lengths required')
    events=[]; log=[]
    with wave.open(str(path),'rb') as src, tempfile.TemporaryDirectory(prefix='fm1-blocks-') as tmp:
        rate=src.getframerate(); total=src.getnframes(); core=round(core_seconds*rate); overlap=round(overlap_seconds*rate)
        if core<=0 or overlap<=0 or not total: raise ValueError('invalid audio')
        for start in range(0,total,core):
            end=min(start+core,total); lo=max(0,start-overlap); hi=min(total,end+overlap)
            src.setpos(lo); data=src.readframes(hi-lo)
            if len(data)!=(hi-lo)*src.getnchannels()*src.getsampwidth(): raise ValueError('truncated WAV')
            block=Path(tmp)/'block.wav'
            with wave.open(str(block),'wb') as out:
                out.setparams((src.getnchannels(),src.getsampwidth(),rate,0,'NONE','not compressed')); out.writeframes(data)
            detected=list(transcribe(block)); kept=0; uncertain=0
            for e in detected:
                t=e.onset+lo/rate
                # Quantize only ownership; retain the original sub-sample event time.
                onset_frame = lo + round(e.onset * rate)
                if start <= onset_frame < end:
                    boundary=(lo>0 and e.onset <= .05) or (hi<total and e.end >= (hi-lo)/rate-.05)
                    ev=replace(e,onset=t,end=e.end+lo/rate,note_off=e.note_off+lo/rate if e.note_off is not None else None,audible_end=e.audible_end+lo/rate if e.audible_end is not None else None,validation='block_boundary_uncertain' if boundary else e.validation)
                    events.append(ev); kept+=1; uncertain+=int(boundary)
            log.append({'core_start':start/rate,'core_end':end/rate,'input_start':lo/rate,'input_end':hi/rate,'detected':len(detected),'kept':kept,'boundary_uncertain':uncertain})
    return events,log
