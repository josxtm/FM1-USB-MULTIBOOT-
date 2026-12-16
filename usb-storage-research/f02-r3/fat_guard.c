/* FM1 USB STORAGE research: read-only geometry gate for the upstream FAT reader. */
#include "msc.h"
#include <stdint.h>
#include <stddef.h>
#include <string.h>

#define SECTOR 512u
#define MAX_READ 16u
#define FAT16_MIN 4085u
#define FAT32_MIN 65525u
#define FAT32_MAX 0x0fffffedu

enum { GUARD_OK=0, GUARD_IO=-1, GUARD_FORMAT=-2, GUARD_BOUNDS=-3, GUARD_UNSUPPORTED=-4 };
typedef struct {
    uint32_t base, total, fat_start, fat_size, data_start, clusters, root_cluster;
    uint32_t media_blocks, spc, fat_type, fats;
} fat_geometry;

static uint32_t rd16(const uint8_t *p){return (uint32_t)p[0]|(uint32_t)p[1]<<8;}
static uint32_t rd32(const uint8_t *p){return rd16(p)|rd16(p+2)<<16;}
static int signature(const uint8_t *p){return p[510]==0x55&&p[511]==0xaa;}
static int read_sector(msc_t *m,uint32_t lba,uint8_t *b){return msc_read(m,lba,1,b)==0?GUARD_OK:GUARD_IO;}
static int supported_part(uint8_t t){return t==0x04||t==0x06||t==0x0e||t==0x0b||t==0x0c;}

/* slot -1: explicit superfloppy. 0..3: explicit primary MBR FAT partition.
 * No automatic fallbacks or GPT. 512-byte logical sectors only. */
int fm1_fat_probe(msc_t *m,int slot,fat_geometry *out){
    uint8_t b[SECTOR]; uint32_t base=0,limit;
    if(!out)return GUARD_FORMAT;
    memset(out,0,sizeof *out);
    if(!m||m->block_size!=SECTOR||!m->blocks||slot< -1||slot>3)return GUARD_UNSUPPORTED;
    limit=m->blocks;
    if(read_sector(m,0,b))return GUARD_IO;
    if(!signature(b))return GUARD_FORMAT;
    if(slot>=0){
        /* Protective/hybrid GPT is intentionally excluded. */
        for(unsigned i=0;i<4;i++)if(b[446u+i*16u+4u]==0xee)return GUARD_UNSUPPORTED;
        const uint8_t *p=b+446u+(unsigned)slot*16u;
        if(!supported_part(p[4])||(p[0]!=0&&p[0]!=0x80))return GUARD_UNSUPPORTED;
        base=rd32(p+8);limit=rd32(p+12);
        if(!base||!limit||base>=m->blocks||limit>m->blocks-base)return GUARD_BOUNDS;
        if(read_sector(m,base,b))return GUARD_IO;
    }
    if(!signature(b)||!((b[0]==0xeb&&b[2]==0x90)||b[0]==0xe9)||rd16(b+11)!=SECTOR)return GUARD_FORMAT;
    if(memcmp(b+3,"EXFAT   ",8)==0||memcmp(b+3,"NTFS    ",8)==0)return GUARD_UNSUPPORTED;
    uint32_t spc=b[13],res=rd16(b+14),fats=b[16],root_entries=rd16(b+17);
    uint32_t total16=rd16(b+19),total32=rd32(b+32),total=total16?total16:total32;
    uint32_t fat16=rd16(b+22),fatsz=fat16?fat16:rd32(b+36);
    if(!spc||spc>64||(spc&(spc-1u))||!res||fats!=2||!fatsz||!total||(total16&&total32))return GUARD_FORMAT;
    if(total>limit||rd32(b+28)!=base)return GUARD_BOUNDS;
    uint64_t rootsec=((uint64_t)root_entries*32u+SECTOR-1u)/SECTOR;
    uint64_t data=(uint64_t)res+(uint64_t)fats*fatsz+rootsec;
    if(data>=total)return GUARD_BOUNDS;
    uint32_t clusters=(uint32_t)((total-data)/spc),type=clusters<FAT32_MIN?16u:32u,root=0;
    if(clusters<FAT16_MIN||clusters>FAT32_MAX)return GUARD_UNSUPPORTED;
    if((uint64_t)fatsz*SECTOR/(type/8u)<(uint64_t)clusters+2u)return GUARD_BOUNDS;
    if(type==16){if(!fat16||!root_entries||root_entries%16u)return GUARD_FORMAT;}
    else{
        root=rd32(b+44);
        if(fat16||root_entries||total16||rd16(b+40)||rd16(b+42)||root<2u||root>=clusters+2u)return GUARD_FORMAT;
    }
    *out=(fat_geometry){base,total,res,fatsz,(uint32_t)data,clusters,root,m->blocks,spc,type,fats};
    return GUARD_OK;
}

/* Partition-relative, bounded read for a trusted geometry returned by probe.
 * Caller must re-probe after media change; identical-capacity replacement is not detected. */
int fm1_fat_read(msc_t *m,const fat_geometry *g,uint32_t lba,uint32_t count,void *buf,size_t capacity){
    if(!m||!g||!buf||!count||count>MAX_READ||m->block_size!=SECTOR||m->blocks!=g->media_blocks)return GUARD_FORMAT;
    if(!g->total||g->base>=m->blocks||g->total>m->blocks-g->base||lba>=g->total||count>g->total-lba||capacity<(size_t)count*SECTOR)return GUARD_BOUNDS;
    return msc_read(m,g->base+lba,(uint16_t)count,buf)==0?GUARD_OK:GUARD_IO;
}
