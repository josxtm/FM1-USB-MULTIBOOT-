/* FAB: offline test of the original pinned NetUMP transcoder.
 * No networking, no Android, no emulator execution.
 */
#include "UMP_Transcoder.h"
#include <stdio.h>
#include <string.h>
#include <stdint.h>
static unsigned checks;
static int roundtrip(uint8_t *msg, unsigned len) {
    uint32_t ump[4]={0};
    uint8_t decoded[16]={0};
    if (!TranscodeMIDI1_UMP(msg,len,ump)) return 0;
    unsigned n=TranscodeUMP_MIDI1(ump,decoded);
    return n==len && memcmp(msg,decoded,len)==0;
}
static int fragmented(unsigned payload) {
    uint8_t msg[256]={0};
    uint32_t ump[4]={0};
    TSYSEX7_Decoder_Control decoder={0};
    unsigned ptr=0, packets=0, done=0;
    msg[0]=0xf0;
    for(unsigned i=1;i<=payload;i++) msg[i]=i&127;
    msg[payload+1]=0xf7;
    while(TranscodeSYSEX_UMP(msg,payload+2,&ptr,ump)) {
        if(++packets>64) return 0;
        unsigned n=RebuildSYSEXFromUMP(ump,&decoder);
        if(n) {
            if(done || n!=payload+2 || memcmp(msg,decoder.SYSEXBuffer,n)) return 0;
            done=1;
        }
    }
    return done && packets==(payload+5)/6;
}
int main(void) {
    for(unsigned ch=0;ch<16;ch++) {
        for(unsigned type=8;type<=14;type++) {
            uint8_t msg[3]={(uint8_t)((type<<4)|ch),60,127};
            unsigned len=(type==12||type==13)?2:3;
            if(!roundtrip(msg,len)) return 1;
            checks++;
        }
    }
    uint8_t sys[][3]={{0xf1,1,0},{0xf2,1,2},{0xf3,3,0},{0xf6,0,0},{0xf8,0,0},{0xfa,0,0},{0xfb,0,0},{0xfc,0,0},{0xfe,0,0},{0xff,0,0}};
    unsigned lens[]={2,3,2,1,1,1,1,1,1,1};
    for(unsigned i=0;i<10;i++) {if(!roundtrip(sys[i],lens[i])) return 2;checks++;}
    for(unsigned n=1;n<=6;n++) {
        uint8_t msg[8]={0xf0,0x7d,1,2,3,4,5,0xf7};
        msg[n+1]=0xf7;
        if(!roundtrip(msg,n+2)) return 3;
        checks++;
    }
    for(unsigned n=7;n<=128;n++) {if(!fragmented(n)) return 4;checks++;}
    uint32_t cc[4]={0x40b04a00,0x3456789a,0,0};
    uint8_t midi[16]={0};
    if(TranscodeUMP_MIDI1(cc,midi)!=3 || midi[0]!=0xb0 || midi[1]!=0x4a || midi[2]!=0x1a) return 5;
    checks++;
    printf("PASS_VALID_INPUT_TRANSCODER cases=%u\n",checks);
    return 0;
}
