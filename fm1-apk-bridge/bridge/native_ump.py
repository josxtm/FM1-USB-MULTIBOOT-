"""Strict offline group-zero MIDI 1.0/UMP adapter; original NetUMP does conversion."""
import ctypes as C
import hashlib
from pathlib import Path
from contract import ContractError
from midi_stream import MidiStream, REALTIME, SYSTEM

U8 = C.c_uint8
U32 = C.c_uint32
UINT = C.c_uint

class NativeUMP:
    def __init__(self, library, *, expected_sha256):
        # Only load a locally built, trusted library. A hash is not an authorization.
        p = Path(library).resolve(strict=True)
        if hashlib.sha256(p.read_bytes()).hexdigest() != expected_sha256:
            raise ContractError('native_library_pin')
        self.lib = C.CDLL(str(p))
        self.lib.TranscodeMIDI1_UMP.argtypes = [C.POINTER(U8), UINT, C.POINTER(U32)]
        self.lib.TranscodeMIDI1_UMP.restype = U8
        self.lib.TranscodeSYSEX_UMP.argtypes = [C.POINTER(U8), UINT, C.POINTER(UINT), C.POINTER(U32)]
        self.lib.TranscodeSYSEX_UMP.restype = U8
        self.lib.TranscodeUMP_MIDI1.argtypes = [C.POINTER(U32), C.POINTER(U8)]
        self.lib.TranscodeUMP_MIDI1.restype = UINT
        self.lib.GetSYSEXChunkFromUMP.argtypes = [C.POINTER(U32), C.POINTER(U8)]
        self.lib.GetSYSEXChunkFromUMP.restype = UINT

    @staticmethod
    def _message(msg):
        if not isinstance(msg, bytes) or not 1 <= len(msg) <= 768:
            raise ContractError('midi_size')
        parser = MidiStream()
        if parser.feed(msg, 0) != [(0, msg)]:
            raise ContractError('one_complete_message_required')
        parser.finish()
        if msg == b'\xf0\xf7':
            raise ContractError('empty_sysex_unsupported')

    def encode(self, msg):
        self._message(msg)
        data = (U8 * len(msg)).from_buffer_copy(msg)
        words = (U32 * 4)()
        packets = []
        if msg[0] == 0xf0 and len(msg) > 8:
            pos = UINT(0)
            for _ in range((len(msg)-2+5)//6):
                if not self.lib.TranscodeSYSEX_UMP(data,len(msg),C.byref(pos),words):
                    raise ContractError('native_sysex_encode')
                packets.append(tuple(words[:2]))
            if self.lib.TranscodeSYSEX_UMP(data,len(msg),C.byref(pos),words):
                raise ContractError('native_sysex_count')
        else:
            if not self.lib.TranscodeMIDI1_UMP(data,len(msg),words):
                raise ContractError('native_encode')
            packets.append(tuple(words[:2 if msg[0]==0xf0 else 1]))
        if self.decode(packets) != msg:
            raise ContractError('native_roundtrip_mismatch')
        return packets

    def decode(self, packets):
        # One complete MIDI message per call. No implicit UMP group merge/downconversion.
        if not isinstance(packets,(list,tuple)) or not 1 <= len(packets) <= 128:
            raise ContractError('ump_packet_count')
        result = bytearray()
        for i, packet in enumerate(packets):
            if not isinstance(packet,(tuple,list)) or not 1 <= len(packet) <= 2 or any(type(w) is not int or not 0 <= w <= 0xffffffff for w in packet):
                raise ContractError('ump_words')
            word = packet[0]
            mt, group = word>>28, (word>>24)&15
            if group or mt not in (1,2,3) or len(packet)!=(2 if mt==3 else 1):
                raise ContractError('ump_type_group_or_size')
            data = (U32*4)(*packet)
            out = (U8*16)()
            if mt==3:
                status, count = (word>>20)&15, (word>>16)&15
                expected = 0 if len(packets)==1 else 1 if i==0 else 3 if i==len(packets)-1 else 2
                if status!=expected or not 1<=count<=6 or (status in (1,2) and count!=6):
                    raise ContractError('sysex_ump_sequence')
                payload = bytes((word>>8&255,word&255))+packet[1].to_bytes(4,'big')
                if any(b>127 for b in payload[:count]) or any(payload[count:]):
                    raise ContractError('sysex_ump_payload')
                n=self.lib.GetSYSEXChunkFromUMP(data,out)
                if n != count+int(status in (0,1))+int(status in (0,3)):
                    raise ContractError('native_sysex_decode')
            else:
                if len(packets)!=1:
                    raise ContractError('multiple_messages')
                status=(word>>16)&255
                if mt==2 and 0x80<=status<=0xef:
                    length=2 if status>>4 in (12,13) else 3
                elif mt==1 and (status in REALTIME or status in SYSTEM):
                    length=1+SYSTEM.get(status,0)
                else:
                    raise ContractError('ump_midi_status')
                payload=bytes((word>>8&255,word&255))
                if any(b>127 for b in payload[:length-1]) or any(payload[length-1:]):
                    raise ContractError('ump_midi_payload')
                n=self.lib.TranscodeUMP_MIDI1(data,out)
                if n!=length:
                    raise ContractError('native_midi_decode')
            if len(result)+n>768:
                raise ContractError('decoded_quota')
            result.extend(out[:n])
        msg=bytes(result)
        self._message(msg)
        return msg
