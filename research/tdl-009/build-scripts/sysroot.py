import os,lzma,re,subprocess,hashlib,concurrent.futures as cf,pathlib
db={}
for p in lzma.open('pk.xz','rt').read().split('\n\n'):
 d=dict(re.findall('^([A-Za-z0-9-]+): (.*)$',p,re.M))
 if d:db[d['Package']]=d
def fetch(pkg):
 d=db[pkg]; dest='deb/'+pkg+'.deb'
 if not os.path.exists(dest):subprocess.run(['curl','-fsSL','--retry','2','https://deb.debian.org/debian/'+d['Filename'],'-o',dest],check=True)
 assert hashlib.sha256(open(dest,'rb').read()).hexdigest()==d['SHA256']
 subprocess.run(['dpkg-deb','-x',dest,'sysroot'],check=True)
 print(pkg,d['Version'],d['SHA256'],flush=True)
os.makedirs('deb',exist_ok=True)
pkgs={'libc6','libgcc-s1','libsdl2-2.0-0'}
while True:
 more={x.strip().split()[0] for k in pkgs for x in db[k].get('Depends','').split(',') if x.strip().startswith('lib') and x.strip().split()[0] in db}
 if more<=pkgs:break
 pkgs.update(more)
print(len(pkgs))
with cf.ThreadPoolExecutor(5) as pool:list(pool.map(fetch,sorted(pkgs)))
