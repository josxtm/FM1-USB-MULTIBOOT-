/* SPDX-License-Identifier: MIT */
#include "msc.h"
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef struct { uint8_t cbw[31]; unsigned calls; uint32_t short_by, residue; } wire;
static int out(void *p,const void *b,uint32_t n) {
    wire *w=p; assert(n==31); memcpy(w->cbw,b,n); w->calls++; return 0;
}
static int in(void *p,void *b,uint32_t n,uint32_t *got) {
    wire *w=p; uint8_t *d=b; memset(d,0,n);
    if(n==13){memcpy(d,"USBS",4);memcpy(d+4,w->cbw+4,4);
      for(unsigned i=0;i<4;i++)d[8+i]=(uint8_t)(w->residue>>(8*i));
      *got=n;
    }else{*got=n-w->short_by;}
    return 0;
}
int main(void){
    wire w={0}; msc_xport x={.ctx=&w,.bulk_out=out,.bulk_in=in};
    msc_t m={.x=&x,.block_size=512,.blocks=8};
    uint8_t b[512]; unsigned before;
    assert(msc_read(&m,7,1,b)==0);
    w.short_by=1; assert(msc_read(&m,7,1,b)==-1); w.short_by=0;
    w.residue=1; assert(msc_read(&m,7,1,b)==-1); w.residue=0;
    before=w.calls; assert(msc_read(&m,UINT32_MAX,1,b)==-1); assert(w.calls==before);
    assert(msc_read(&m,8,1,b)==-1);
    assert(msc_read(&m,0,1,0)==-1);
    assert(msc_read(&m,0,0,0)==0);
    assert(msc_command_in(&m,0,6,b,512)==-1);
    assert(msc_probe(&m,&x,1)==-1);
    puts("MSC strict regression: 9 cases PASS");
    return 0;
}
