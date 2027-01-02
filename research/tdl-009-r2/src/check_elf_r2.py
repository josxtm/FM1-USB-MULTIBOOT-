import re,subprocess,pathlib,hashlib,json
root=pathlib.Path(__file__).resolve().parents[1]
checks=[]
for p in sorted((root/'bin').glob('*/*')):
    header=subprocess.check_output(['readelf','-hW',p],text=True); ph=subprocess.check_output(['readelf','-lW',p],text=True); dyn=subprocess.check_output(['readelf','-dW',p],text=True); versions=subprocess.check_output(['readelf','-VW',p],text=True)
    loads=[x.split() for x in ph.splitlines() if x.strip().startswith('LOAD ')]
    stack=[x.split() for x in ph.splitlines() if x.strip().startswith('GNU_STACK ')]
    needed=re.findall(r'Shared library: \[(.*?)\]',dyn)
    assert 'AArch64' in header and re.search(r'Type:\s+DYN',header) and loads and stack,p
    assert all(not ('W' in ''.join(x[6:-1]) and 'E' in ''.join(x[6:-1])) for x in loads),p
    assert all('E' not in ''.join(x[6:-1]) for x in stack),p
    android=p.parent.name=='android-arm64'
    glibc=[tuple(map(int,m.split('.'))) for m in re.findall(r'Name: GLIBC_(\d+\.\d+)',versions)]
    if android:
        assert '[Requesting program interpreter: /system/bin/linker64]' in ph and all(int(x[-1],16)>=16384 and int(x[1],16)%16384==int(x[2],16)%16384 for x in loads),p
        assert set(needed)=={'libdl.so','libm.so','libc.so'} and not glibc,p
    else:
        assert '[Requesting program interpreter: /lib/ld-linux-aarch64.so.1]' in ph and max(glibc)<=(2,34),p
    checks.append({'file':str(p.relative_to(root)),'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'abi':'Android ARM64 API31' if android else 'Linux AArch64 GNU glibc<=2.34','load_alignment':[int(x[-1],16) for x in loads],'needed':needed,'gnu_stack_nonexec':True,'no_wx_load':True,'execution':'NOT_TESTED'})
print(json.dumps(checks,indent=2)); assert len(checks)==5
