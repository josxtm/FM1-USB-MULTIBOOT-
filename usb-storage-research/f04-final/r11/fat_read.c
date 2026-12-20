/* Independent bounded reader for the synthetic FM1 FAT32 geometry only. */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
static uint32_t u32(const uint8_t*p){return (uint32_t)p[0]|(uint32_t)p[1]<<8|(uint32_t)p[2]<<16|(uint32_t)p[3]<<24;}
static unsigned u16(const uint8_t*p){return p[0]|(unsigned)p[1]<<8;}
int read_root(const uint8_t *im,size_t n,unsigned start,const uint8_t *name,uint8_t*out,size_t cap,size_t *written){
 if(!written)return -1;
 *written=0;
 if(!im||!name||!out||(start!=0&&start!=2048)||n!=(size_t)(start+66583)*512)return -1;
 const uint8_t*b=im+(size_t)start*512;
 if(start&&(im[450]!=12||u32(im+454)!=start||u32(im+458)!=66583||u16(im+510)!=0xaa55))return -2;
 if(u16(b+11)!=512||b[13]!=1||u16(b+14)!=32||b[16]!=2||u32(b+32)!=66583||u32(b+36)!=513||u32(b+44)!=2||u16(b+510)!=0xaa55||memcmp(b,b+6*512,512))return -2;
 const uint8_t*f=b+32*512,*g=f+513*512,*root=g+513*512;
 if(memcmp(f,g,513*512)|| (u32(f+8)&0xfffffff)<0xffffff8)return -3;
 const uint8_t*e=NULL;
 for(unsigned i=0;i<16;i++){const uint8_t*p=root+32*i;if(!p[0])break;if(p[0]!=0xe5&&!memcmp(p,name,11)){if(e||p[11]!=32)return -4;e=p;}}
 if(!e)return -4;
 uint32_t size=u32(e+28),c=(uint32_t)u16(e+20)<<16|u16(e+26),chain[8];
 if(!size||size>4096||size>cap)return -5;
 unsigned count=(size+511)/512;
 for(unsigned i=0;i<count;i++){if(c<3||c>=65527)return -6;for(unsigned j=0;j<i;j++)if(chain[j]==c)return -6;chain[i]=c;c=u32(f+4*c)&0xfffffff;}
 if(c<0xffffff8)return -6;
 size_t pos=0;for(unsigned i=0;i<count;i++){size_t len=size-pos;if(len>512)len=512;memcpy(out+pos,root+(size_t)(chain[i]-2)*512,len);pos+=len;}
 *written=pos;return 0;
}
