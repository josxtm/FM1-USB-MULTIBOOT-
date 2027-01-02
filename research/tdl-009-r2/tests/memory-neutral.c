/* TDL-009 R2: neutral mmap ownership oracle, Linux host only. No engine/JIT/firmware. */
#define _GNU_SOURCE
#include <sys/mman.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dirent.h>
#include <errno.h>
#include <assert.h>
static int fds(void){DIR*d=opendir("/proc/self/fd");if(!d)return -1;int n=0;while(readdir(d))n++;closedir(d);return n;}
int main(void){
 size_t page=(size_t)sysconf(_SC_PAGESIZE), length=page*2;uint64_t va=UINT64_C(1)<<32;assert(page && !(page&(page-1)) && sizeof(size_t)==8);
 int before=fds();for(unsigned i=0;i<33;i++){
  uint8_t*original=malloc(length);assert(original);memset(original,(int)i,length);
  void*base=mmap(NULL,(size_t)va,PROT_NONE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE,-1,0);assert(base!=MAP_FAILED);
  int fd=memfd_create("tdl-neutral",MFD_CLOEXEC);assert(fd>=0);assert(ftruncate(fd,length)==0);
  uint8_t*host=mmap(NULL,length,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);assert(host!=MAP_FAILED);
  uint8_t*alias=(uint8_t*)base+0x1c00000;assert(mmap(alias,length,PROT_READ|PROT_WRITE,MAP_SHARED|MAP_FIXED,fd,0)==alias);assert(close(fd)==0);
  memcpy(host,original,length);assert(memcmp(host,alias,length)==0);alias[page+7]^=0x5a;assert(host[page+7]==((uint8_t)i^0x5a));
  memcpy(original,host,length);assert(original[page+7]==((uint8_t)i^0x5a));assert(munmap(host,length)==0);assert(munmap(base,(size_t)va)==0);free(original);
 }
 int after=fds();assert(before>=0 && before==after);printf("NEUTRAL_LINUX_ONLY cycles=33 data_parity=33 fd_before=%d fd_after=%d page=%zu reserved_va=%llu\n",before,after,page,(unsigned long long)va);return 0;
}
