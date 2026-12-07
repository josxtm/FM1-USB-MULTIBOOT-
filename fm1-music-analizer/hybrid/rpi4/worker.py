"""Apply limits and Linux parent-death protection before launching an engine."""
import ctypes,os,resource,signal,sys
parent=os.getppid()
if sys.platform!='linux':raise RuntimeError('Linux required')
libc=ctypes.CDLL(None,use_errno=True)
if libc.prctl(1,signal.SIGKILL,0,0,0)!=0:raise OSError(ctypes.get_errno(),'PR_SET_PDEATHSIG failed')
if os.getppid()!=parent or parent==1:raise RuntimeError('parent process no longer available')
limit=int(sys.argv[1]);resource.setrlimit(resource.RLIMIT_AS,(limit,limit));os.execvpe(sys.argv[2],sys.argv[2:],os.environ)
