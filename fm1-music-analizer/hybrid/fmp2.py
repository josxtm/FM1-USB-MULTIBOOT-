"""Independent, strict readers for the documented FMP2/2 and FVS1 transports.

Profiles are acoustic approximations, not FM preset identification. No renderer
or calibration is implied by successful decoding.
"""
import math,struct,zlib
ROWS=(200,82,82,200,82,82)
BODY_BYTES=11672

def decode_fmp2(data,expected_sha256=None):
    import hashlib
    if not isinstance(data,bytes) or not 6 <= len(data) <= 16384 or data[:4]!=b'FMP2': raise ValueError('invalid FMP2 container')
    if expected_sha256 is not None and hashlib.sha256(data).hexdigest()!=expected_sha256: raise ValueError('FMP2 SHA-256 mismatch')
    try:
        d=zlib.decompressobj(); body=d.decompress(data[4:],BODY_BYTES+1)
        if len(body)!=BODY_BYTES or not d.eof or d.unused_data or d.unconsumed_tail: raise ValueError('invalid FMP2 stream or length')
    except zlib.error as exc: raise ValueError('invalid FMP2 compression or checksum') from exc
    result=[];pos=0
    for nrows in ROWS:
        scale=struct.unpack_from('<f',body,pos)[0];pos+=4
        if not math.isfinite(scale) or scale<=0:raise ValueError('invalid FMP2 scale')
        previous=[0]*16;matrix=[]
        for _ in range(nrows):
            row=[]
            for col in range(16):
                value=(previous[col]+body[pos])%256;pos+=1;previous[col]=value
                row.append(0.0 if value==0 else scale*10**((-72+(value-1)*72/254)/20))
            matrix.append(row)
        result.append(matrix)
    if pos!=len(body):raise ValueError('invalid FMP2 body')
    return result

def encode_fmp2(matrices):
    if len(matrices)!=len(ROWS):raise ValueError('six matrices required')
    body=bytearray()
    for mat,nrows in zip(matrices,ROWS):
        if len(mat)!=nrows or any(len(row)!=16 for row in mat):raise ValueError('invalid matrix dimensions')
        values=[float(v) for row in mat for v in row]
        if any(not math.isfinite(v) or v<0 for v in values):raise ValueError('invalid magnitude')
        scale=max(max(values),1e-12)
        try: packed=struct.pack('<f',scale)
        except (OverflowError,struct.error) as exc: raise ValueError('invalid scale') from exc
        if not math.isfinite(struct.unpack('<f',packed)[0]): raise ValueError('invalid scale')
        body.extend(packed);previous=[0]*16
        for row in mat:
            for col,raw in enumerate(row):
                value=float(raw);db=20*math.log10(value/scale) if value>0 else -math.inf
                q=0 if db < -72 else max(1,min(255,round(1+254*(db+72)/72)))
                body.append((q-previous[col])%256);previous[col]=q
    data=b'FMP2'+zlib.compress(bytes(body),9)
    if len(data)>16384:raise ValueError('encoded FMP2 too large')
    return data

def decode_fvs1(data,*,profile_bytes=None,profile_sha256=None,supplement_sha256=None):
    import hashlib
    if not isinstance(data,bytes) or len(data)!=285 or data[:4]!=b'FVS1' or data[4] not in (0,1):raise ValueError('invalid FVS1')
    if any(v==128 for v in data[5:245]):raise ValueError('reserved FVS1 value')
    if not isinstance(profile_bytes,bytes) or profile_sha256 is None or supplement_sha256 is None:raise ValueError('profile and explicit association hashes required')
    if len(profile_sha256)!=64 or any(c not in '0123456789abcdef' for c in profile_sha256) or hashlib.sha256(data).hexdigest()!=supplement_sha256:raise ValueError('invalid association')
    decode_fmp2(profile_bytes,expected_sha256=profile_sha256)
    shape=struct.unpack('<240b',data[5:245]); level=struct.unpack('<20h',data[245:])
    return {'enabled':bool(data[4]),'shape_log':[x*4/127 for x in shape],'level_log':[x/2048 for x in level],'profile_sha256':profile_sha256,'supplement_sha256':supplement_sha256,'status':'decoded_only_not_validated_for_application'}
