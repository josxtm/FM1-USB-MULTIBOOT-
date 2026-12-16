/* Research-only bounded FAT32 root reader, original fat_ro used for lookup/read. */
#include "fat_ro.h"
#include "fat_guard.c"
#define FILE_LIMIT (1024u*1024u)

typedef struct {msc_t *m; fat_geometry g; fat_medium med; fat_t fs;} volume;
static int guarded(void *ctx,uint32_t lba,uint32_t count,void *buf){
    volume *v=ctx;
    if(count>16u)return -1;
    return fm1_fat_read(v->m,&v->g,lba,count,buf,(size_t)count*512u);
}
static int mount(volume *v,msc_t *m,int slot){
    memset(v,0,sizeof *v);v->m=m;
    if(fm1_fat_probe(m,slot,&v->g)||v->g.fat_type!=32u)return -1;
    v->med=(fat_medium){v,guarded};
    if(fat_mount(&v->fs,&v->med))return -1;
    return v->fs.base_lba==0&&v->fs.type==32&&v->fs.spc==v->g.spc&&v->fs.clusters==v->g.clusters&&v->fs.root_clus==v->g.root_cluster&&v->fs.fat_lba==v->g.fat_start&&v->fs.data_lba==v->g.data_start?0:-1;
}
static int valid_cluster(const volume *v,uint32_t c){return c>=2&&c<v->g.clusters+2u;}
static int fat_next(volume *v,uint32_t c,uint32_t *next){
    uint8_t a[512],b[512];
    if(!valid_cluster(v,c)||c/128u>=v->g.fat_size)return -1;
    uint32_t lba=v->g.fat_start+c/128u,off=(c%128u)*4u;
    if(guarded(v,lba,1,a)||guarded(v,lba+v->g.fat_size,1,b))return -1;
    uint32_t x=rd32(a+off)&0x0fffffffu,y=rd32(b+off)&0x0fffffffu;
    if(x!=y)return -1;
    *next=x;return 0;
}
static int chain(volume *v,uint32_t first,uint32_t size){
    uint32_t bytes=v->g.spc*512u,n=(size+bytes-1u)/bytes,c=first,next;
    if(!size||size>FILE_LIMIT||n>v->g.clusters)return -1;
    for(uint32_t i=0;i<n;i++){
        if(fat_next(v,c,&next))return -1;
        if(i+1u==n)return next>=0x0ffffff8u?0:-1;
        if(!valid_cluster(v,next)||next==v->g.root_cluster)return -1;
        c=next;
    }
    return -1;
}
static int shortpath(const uint8_t name[11],char path[13]){
    unsigned n=0;
    for(unsigned part=0;part<2;part++){
        unsigned start=part?8:0,end=part?11:8,space=0,used=0;
        if(part&&name[8]!=' ')path[n++]='.';
        for(unsigned i=start;i<end;i++){
            unsigned c=name[i];if(c==' '){space=1;continue;}
            if(space||!((c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_'))return -1;
            path[n++]=(char)c;used++;
        }
        if(!part&&!used)return -1;
    }
    path[n]=0;return 0;
}
/* Single-cluster root, ASCII uppercase 8.3 only; reject LFN rather than guessing.
 * Caller MUST keep medium stable throughout and independently verify expected digest.
 * Output is not usable unless return 0 and external digest matches. */
int fm1_extract_root(msc_t *m,int slot,const uint8_t name[11],void *out,size_t cap,uint32_t *written){
    volume v;char path[13];uint8_t sec[512];uint32_t next,first=0,size=0,found=0;int end=0;
    if(!written)return -1;
    *written=0;
    if(!name||!out||shortpath(name,path)||mount(&v,m,slot))return -1;
    if(fat_next(&v,v.g.root_cluster,&next)||next<0x0ffffff8u)return -1;
    uint32_t root=v.g.data_start+(v.g.root_cluster-2u)*v.g.spc;
    for(uint32_t i=0;i<v.g.spc&&!end;i++){
        if(guarded(&v,root+i,1,sec))return -1;
        for(unsigned j=0;j<512;j+=32){
            const uint8_t *e=sec+j;
            if(!e[0]){end=1;break;}
            if(e[0]==0xe5)continue;
            if(e[11]==0x0f)return -1;
            if(e[11]&0x08)continue;
            if(memcmp(e,name,11))continue;
            if(e[11]&0x10||++found!=1)return -1;
            first=rd16(e+26)|(rd16(e+20)<<16);size=rd32(e+28);
        }
    }
    if(found!=1||!size||size>cap||size>FILE_LIMIT||first==v.g.root_cluster||chain(&v,first,size))return -1;
    uint32_t actual_size,actual_first;
    if(fat_stat(&v.fs,path,&actual_size,&actual_first)||actual_size!=size||actual_first!=first)return -1;
    if(fat_read(&v.fs,first,size,0,out,size)!=(int)size){memset(out,0,size);return -1;}
    *written=size;return 0;
}
