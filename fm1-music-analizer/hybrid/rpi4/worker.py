"""Set a hard address-space ceiling in the child before replacing it with the engine."""
import os,resource,sys
limit=int(sys.argv[1]);resource.setrlimit(resource.RLIMIT_AS,(limit,limit));os.execvpe(sys.argv[2],sys.argv[2:],os.environ)
