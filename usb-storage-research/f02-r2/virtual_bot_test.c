/* Synthetic USB MSC BOT transport, no hardware or real disk access. */
#include "msc.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define SECTORS 32u
#define BLOCK 512u
#define MAX_READ 4u
enum fault { NONE, SHORT, RESIDUE, BAD_TAG, BAD_SIG, STALL, PHASE, CORRUPT };
typedef struct {
    uint8_t disk[SECTORS*BLOCK], data[MAX_READ*BLOCK];
    uint32_t tag, len, residue, reads, resets, rejected;
    unsigned phase, online, status;
    enum fault fault;
} stick;
static uint32_t le(const uint8_t *p){return (uint32_t)p[0]|(uint32_t)p[1]<<8|(uint32_t)p[2]<<16|(uint32_t)p[3]<<24;}
static void put(uint8_t *p,uint32_t v){for(unsigned i=0;i<4;i++)p[i]=(uint8_t)(v>>(i*8));}
static void be(uint8_t *p,uint32_t v){for(unsigned i=0;i<4;i++)p[i]=(uint8_t)(v>>((3-i)*8));}
static int out(void *ctx,const void *buf,uint32_t n){
    stick *s=ctx; const uint8_t *p=buf;
    if(!s->online||s->phase||n!=31||memcmp(p,"USBC",4)||p[13]||!p[14]||p[14]>16)return -1;
    s->tag=le(p+4); s->len=le(p+8);s->status=0;s->residue=0;
    if(s->len>sizeof s->data || (s->len && p[12]!=128))return -1;
    memset(s->data,0,sizeof s->data);
    switch(p[15]){
        case 0: if(s->len)s->status=1;break;
        case 0x25: if(s->len!=8){s->status=1;break;}be(s->data,SECTORS-1);be(s->data+4,BLOCK);break;
        case 0x12: if(s->len!=36){s->status=1;break;}memcpy(s->data+8,"FM1 TEST",8);break;
        case 0x28:{uint32_t lba=(uint32_t)p[17]<<24|(uint32_t)p[18]<<16|(uint32_t)p[19]<<8|p[20];uint32_t count=(uint32_t)p[22]<<8|p[23];
            if(!count||count>MAX_READ||lba>=SECTORS||count>SECTORS-lba||s->len!=count*BLOCK){s->status=1;break;}
            memcpy(s->data,s->disk+lba*BLOCK,s->len);s->reads++;break;}
        default:s->rejected++;s->status=1;break;
    }
    s->phase=s->len?1:2;return 0;
}
static int in(void *ctx,void *buf,uint32_t n,uint32_t *got){
    stick *s=ctx;uint8_t *p=buf;*got=0;
    if(!s->online||!s->phase)return -1;
    if(s->fault==STALL){s->fault=NONE;return -1;}
    if(s->phase==1){if(n!=s->len)return -1;memcpy(p,s->data,n);*got=n;
        if(s->fault==SHORT){*got=n-1;s->fault=NONE;}
        if(s->fault==CORRUPT){p[0]^=1;s->fault=NONE;}
        s->phase=2;return 0;}
    if(n!=13)return -1;
    memcpy(p,s->fault==BAD_SIG?"FAIL":"USBS",4);put(p+4,s->tag+(s->fault==BAD_TAG));put(p+8,s->fault==RESIDUE?1:s->residue);p[12]=(uint8_t)(s->fault==PHASE?2:s->status);
    *got=n;s->phase=0;s->fault=NONE;return 0;
}
static void reset(void *ctx){stick *s=ctx;s->phase=0;s->resets++;}
int main(void){
    stick s={.online=1};msc_xport x={.ctx=&s,.bulk_out=out,.bulk_in=in,.reset_recovery=reset};msc_t m={0};uint8_t b[MAX_READ*BLOCK],inq[36];
    for(unsigned i=0;i<sizeof s.disk;i++)s.disk[i]=(uint8_t)(i*13u+(i>>9));
    assert(msc_probe(&m,&x,0)==0&&m.blocks==SECTORS&&m.block_size==BLOCK);
    assert(msc_inquiry(&m,inq)==0&&!memcmp(inq+8,"FM1 TEST",8));
    assert(msc_read(&m,0,1,b)==0&&!memcmp(b,s.disk,BLOCK));
    assert(msc_read(&m,28,4,b)==0&&!memcmp(b,s.disk+28*BLOCK,4*BLOCK));
    assert(msc_read(&m,31,2,b)==-1);
    assert(msc_read(&m,UINT32_MAX,1,b)==-1);
    s.fault=SHORT;assert(msc_read(&m,1,1,b)==-1);
    s.fault=RESIDUE;assert(msc_read(&m,1,1,b)==-1);
    s.fault=BAD_TAG;assert(msc_read(&m,1,1,b)==0&&s.resets==1);
    s.fault=BAD_SIG;assert(msc_read(&m,1,1,b)==0&&s.resets==2);
    s.fault=STALL;assert(msc_read(&m,1,1,b)==0&&s.resets==3);
    s.fault=PHASE;assert(msc_read(&m,1,1,b)==-1&&s.resets==4);
    assert(msc_read(&m,1,1,b)==0);
    s.online=0;assert(msc_read(&m,1,1,b)==-1);
    s.online=1;reset(&s);assert(msc_probe(&m,&x,0)==0&&msc_read(&m,1,1,b)==0);
    s.fault=CORRUPT;assert(msc_read(&m,1,1,b)==0&&memcmp(b,s.disk+BLOCK,BLOCK)!=0); /* BOT alone cannot detect payload corruption */
    uint32_t tag=m.tag;
    uint8_t write_cmd[10]={0x2a};assert(msc_command_in(&m,write_cmd,10,b,0)==-1&&s.rejected==0&&m.tag==tag);
    uint8_t raw_read[10]={0x28};assert(msc_command_in(&m,raw_read,10,b,512)==-1&&m.tag==tag);
    uint8_t format[6]={4};assert(msc_command_in(&m,format,6,b,0)==-1&&m.tag==tag);
    uint8_t inquiry[6]={0x12,0,0,0,36,0};assert(msc_command_in(&m,inquiry,6,inq,36)==0);
    inquiry[1]=1;tag=m.tag;assert(msc_command_in(&m,inquiry,6,inq,36)==-1&&m.tag==tag);
    m.block_size=UINT32_MAX;assert(msc_read(&m,0,1,b)==-1&&m.tag==tag);
    for(unsigned i=0;i<sizeof s.disk;i++)assert(s.disk[i]==(uint8_t)(i*13u+(i>>9)));
    puts("Virtual BOT hardened: all assertions PASS");return 0;
}
