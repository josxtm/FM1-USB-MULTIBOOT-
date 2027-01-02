import ctypes,json,os,pathlib
# No engine, no instruction execution, no RWX. Only neutral mapping/protection capability checks.
def require(v,m):
 if not v:raise RuntimeError(m)
require(os.getuid()!=0,'UID');s=dict(x.split(':',1) for x in pathlib.Path('/proc/self/status').read_text().splitlines() if ':' in x)
require(int(s['CapEff'].strip(),16)==0 and s['NoNewPrivs'].strip()=='1','caps/no-new-privs')
for p in ('/usr','/inputs','/code'):require(os.statvfs(p).f_flag&os.ST_RDONLY,'RO '+p)
require(not pathlib.Path('/dev/snd').exists() and not pathlib.Path('/dev/bus/usb').exists() and not pathlib.Path('/home/runner').exists(),'device/host scope')
interfaces=[l.split(':',1)[0].strip() for l in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:]]
require(interfaces==['lo'],'net namespace interfaces')
require(len(pathlib.Path('/proc/net/route').read_text().splitlines())==1,'routing table')
# Probe memory API using inert bytes, never jump into mapping. Fail closed if policy refuses.
libc=ctypes.CDLL(None,use_errno=True);libc.mmap.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_long];libc.mmap.restype=ctypes.c_void_p
libc.mprotect.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int];libc.munmap.argtypes=[ctypes.c_void_p,ctypes.c_size_t]
page=os.sysconf('SC_PAGESIZE');require(page in (4096,16384),'page')
p=libc.mmap(None,page,0,0x22,-1,0);require(p!=ctypes.c_void_p(-1).value,'mmap')
try:
 require(libc.mprotect(p,page,3)==0,'RW denied');ctypes.memset(p,0,page);require(libc.mprotect(p,page,5)==0,'RX denied');require(libc.mprotect(p,page,3)==0,'RW restore denied')
finally:require(libc.munmap(p,page)==0,'munmap')
print('TDL_NEUTRAL_PASS',json.dumps({'uid':os.getuid(),'interfaces':interfaces,'page':page,'executable_code_run':False,'firmware_booted':False}))
