# SPDX-License-Identifier: GPL-3.0-only
# Offline: produce only synthetic immutable RX test data; no device access.
import json, hashlib, struct
from pathlib import Path
out=[]
def packed(raw):
    n=int.from_bytes(bytes(raw),'little')
    return bytes([240]+[(n>>(7*i))&127 for i in range((len(raw)*8+6)//7)]+[247])
def base(cmd,body,ln=None,chk=0):
    return packed(bytes([0,89,cmd])+ (len(body) if ln is None else ln).to_bytes(3,'little')+bytes(body)+bytes([(~sum(body)+chk)&255]))
def b1(x=0,y=0,runs=(2,31,112,3)):
    return bytes([240,125,70,83,1,y%128,y//128,x%128,x//128,*runs,247])
def b2(cmd,*b): return bytes([240,125,66,83,cmd,*b,247])
def frame(id,family,expect,raw,**extras):
    out.append(dict(id=id,family=family,expect=expect,hex=raw.hex(),**extras))
def fill(x,y,w,h,seq,c):
    return base(82,[x,y,w,h,seq,c>>8,c&255])
def rect(x,y,w,h,seq,code):
    return base(81,[x,y,w,h,seq,*code])
h=base(80,[5,1,239,239])
frame('base-hello-5','BASE','HELLO',h,version=5)
for name,v in [('future',6),('future-max',255),('zero',0)]:
    frame('base-hello-'+name,'BASE','INVALID' if v==0 else 'HELLO',base(80,[v,1,239,239]),version=v)
frame('base-hello-off','BASE','HELLO',base(80,[5,0,239,239]),version=5,enabled=False)
for name,body in [('geometry',[5,1,238,239]),('flag',[5,2,239,239]),('short',[5,1,239])]:
    frame('base-hello-'+name,'BASE','INVALID',base(80,body))
frame('base-length24','BASE','INVALID',base(80,[5,1,239,239],ln=65540))
frame('base-checksum','BASE','INVALID',base(80,[5,1,239,239],chk=1))
frame('base-padding','BASE','INVALID',h[:-2]+bytes([h[-2]|64,247]))
frame('base-trailing','BASE','INVALID',h[:-1]+bytes([0,247]))
frame('base-truncated','UNKNOWN','IGNORED',h[:-1])
frame('base-high-bit','UNKNOWN','IGNORED',h[:5]+bytes([128])+h[6:])
frame('base-foreign','UNKNOWN','IGNORED',base(0x58,[]))
frame('base-fill-all','BASE','PIXELS',fill(0,0,240,240,254,0xF81F),region=[0,0,240,240],sequence=254,uniform=0xF81F)
frame('base-fill-green','BASE','PIXELS',fill(0,0,1,1,255,0x07E0),region=[0,0,1,1],sequence=255,uniform=0x07E0)
frame('base-fill-blue','BASE','PIXELS',fill(239,239,1,1,0,0x001F),region=[239,239,1,1],sequence=0,uniform=0x001F)
frame('base-fill-dup','BASE','PIXELS',fill(239,239,1,1,0,0xFFFF),region=[239,239,1,1],sequence=0,uniform=0xFFFF)
frame('base-fill-gap','BASE','PIXELS',fill(1,0,1,1,2,0),region=[1,0,1,1],sequence=2,uniform=0)
frame('base-fresh-all','BASE','PIXELS',fill(0,0,240,240,70,0),region=[0,0,240,240],sequence=70,uniform=0)
frame('base-edge','BASE','INVALID',fill(239,239,2,1,0,0))
frame('base-width-zero','BASE','INVALID',fill(0,0,0,1,0,0))
frame('base-fill-length','BASE','INVALID',base(82,[0,0,1,1,0,255,255,0]))
c=0x801F
frame('base-rle-cache','BASE','PIXELS',rect(3,4,3,1,255,[192,c>>8,c&255,128|((c*40503)>>10&63),0]),region=[3,4,3,1],sequence=255,uniform=c)
for name,code in [('overflow',[2]),('underflow',[0]),('truncated',[192,255])]:
    frame('base-rle-'+name,'BASE','INVALID',rect(3,4,2,1,0,code))
for n in [21,26,27,31]:
    frame('base-panel-'+str(n),'BASE','INVALID' if n==26 else 'PANEL',base(83,[0]*n))
frame('base-panel-master-out','BASE','INVALID',base(83,[0]*13+[1,16]+[0]*12))
frame('base-ack','BASE','ACK',base(84,[9,1,1]))
frame('base-ack-flag','BASE','INVALID',base(84,[9,1,2]))
def v5(id,op,body,status,**extras):
    frame(id,'UNKNOWN','IGNORED',base(op,body),v5=dict(opcode=op,status=status,**extras))
v5('midi-one',85,[9,144,60,100],'METADATA_ONLY',bodyBytes=4,midiPacketCount=1)
v5('midi-max',85,[9,144,60,100]*32,'METADATA_ONLY',bodyBytes=128,midiPacketCount=32)
for name,body in [('partial',[9,144,60]),('empty',[]),('reserved-cin',[0,0,0,0]),('too-many',[9,144,60,100]*33)]:
    v5('midi-'+name,85,body,'SHAPE_INVALID',bodyBytes=len(body))
v5('sig-four',86,[0,128,255,255],'METADATA_ONLY',bodyBytes=4)
v5('sig-short',86,[0,128,255],'SHAPE_INVALID',bodyBytes=3)
frame('sig-bad-checksum','UNKNOWN','IGNORED',base(86,[0,128,255,255],chk=1),v5=dict(opcode=86,status='ENVELOPE_INVALID'))
v5('state-first',87,[0,0,4,0,128,255],'METADATA_ONLY',bodyBytes=6,chunkOffset=0,snapshotBytes=4)
v5('state-last',87,[2,0,4,0,25,50],'METADATA_ONLY',bodyBytes=6,chunkOffset=2,snapshotBytes=4)
v5('state-max',87,[0,0,0,24]+[255]*968,'METADATA_ONLY',bodyBytes=972,chunkOffset=0,snapshotBytes=6144)
for name,body in [('empty',[0,0,4,0]),('bad-offset',[4,0,4,0,1]),('bad-tail',[3,0,4,0,1,2]),('bad-total',[0,0,1,24,1]),('zero-total',[0,0,0,0,1]),('oversize',[0,0,0,24]+[1]*969)]:
    v5('state-'+name,87,body,'SHAPE_INVALID',bodyBytes=len(body))
frame('big1-edge','BIG1','PIXELS',b1(238,239),region=[238,239,2,1],uniform=0xF81F)
frame('big1-overrun','BIG1','INVALID',b1(239,239))
frame('big1-bad-color','BIG1','INVALID',b1(runs=(1,31,112,4)))
frame('big1-truncated-run','BIG1','INVALID',b1(runs=(1,31,112)))
frame('big1-no-run','BIG1','INVALID',b1(runs=()))
frame('big1-unknown','BIG1','IGNORED',bytes.fromhex('f07d465309f7'))
frame('big2-info','BIG2','HELLO',b2(1,2,112,1,112,1,0),version=2)
frame('big2-future','BIG2','INVALID',b2(1,3,112,1,112,1,0))
frame('big2-format','BIG2','INVALID',b2(1,2,112,1,112,1,1))
frame('big2-geometry','BIG2','INVALID',b2(1,2,111,1,112,1,0))
frame('big2-rect','BIG2','PIXELS',b2(2,110,1,111,1,2,0,1,0,115,112,31,64),region=[238,239,2,1],uniform=0xF81F)
for name,code in [('truncated',[115,112]),('underflow',[64,]),('overflow',[66]),('reserved',[116])]:
    frame('big2-'+name,'BIG2','INVALID',b2(2,110,1,111,1,2,0,1,0,*code))
frame('big2-sync','BIG2','SYNC',b2(3))
frame('big2-sync-extra','BIG2','INVALID',b2(3,0))
frame('big2-unknown','BIG2','IGNORED',b2(9))
def g(p): return hashlib.sha256(struct.pack('<'+'H'*len(p),*p)).hexdigest()
colors=[0xF81F]*57600
colors[0]=0x07E0
colors[57599]=0x001F
doc={
 'schema':'fm1-s02-rx-fixtures/1',
 'license':'GPL-3.0-only',
 'materials':'SYNTHETIC_OWNED_NO_HARDWARE',
 'expectedTxAttempts':0,'expectedTxBytes':0,
 'frames':out,
 'screenS03Oracle':[
  {'id':'base-start','rx':['base-hello-5','base-fill-all','base-fill-green','base-fill-blue','base-fill-dup'],'expectedCurrentCoverage':57600,'expectedSequenceMissing':0,'expectedFrameRgb565LeSha256':g(colors)},
  {'id':'base-ignored','rx':['midi-one','sig-four','state-first','state-last','big2-rect'],'expectedCurrentCoverage':57600,'expectedSequenceMissing':0,'expectedFrameRgb565LeSha256':g(colors)},
  {'id':'base-sequence-gap','rx':['base-fill-gap'],'expectedCurrentCoverage':1,'expectedSequenceMissing':1,'historicalScreenCoverageS01':57600,'expectedCurrentImageComplete':False},
  {'id':'entry-loss','inputLostBytes':17,'expectedCurrentCoverage':0,'expectedSequenceMissing':1,'historicalScreenCoverageS01':57600,'expectedCurrentImageComplete':False},
  {'id':'base-full-rx-recovery','rx':['base-fresh-all'],'expectedCurrentCoverage':57600,'expectedSequenceMissing':1,'expectedFrameRgb565LeSha256':g([0]*57600)},
  {'id':'physical-disconnect-model','closeAndNew':True,'expectedCurrentCoverage':0,'expectedSequenceMissing':0,'expectedCurrentImageComplete':False},
  {'id':'big2-partial-sync','rx':['big2-info','big2-rect','big2-sync'],'expectedCurrentCoverage':2,'expectedSequenceMissing':0,'expectedCurrentImageComplete':False}
 ]
}
(Path(__file__).resolve().parents[1] / 'core/src/test/resources/steppa-s02-rx-vectors.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
print(len(out))
