"""Verified local bootstrap and virtual-flash snapshots; no network or hardware."""
import json, os, shutil, tarfile
from pathlib import Path
from fm1_lab import ENGINE_SHA, LIVE_SHA, FELUCCA_SHA, sha

DIST='fm1-emu-0.6.0-linux-x86_64'
FLASH_SIZE=1048576
MEMBERS={'fm1-live':LIVE_SHA,'fm1-emu':'ea81fe9c400f5e093d628d9f59f199a52e78b629ea31933238a0b97541822ce0'}

def prepare(archive, firmware, root, firmware_sha=FELUCCA_SHA):
    """Rehydrate in a new private workspace using exact acquired originals."""
    archive,firmware,root=map(Path,(archive,firmware,root))
    if archive.stat().st_size!=3039602 or sha(archive)!=ENGINE_SHA: raise ValueError('archive identity mismatch')
    if firmware.suffix!='.fwsc' or sha(firmware)!=firmware_sha: raise ValueError('firmware identity mismatch')
    root.mkdir(mode=0o700,parents=True,exist_ok=False)
    with tarfile.open(archive,'r:gz') as tar:
        for name,digest in MEMBERS.items():
            member=tar.getmember(DIST+'/'+name)
            if not member.isfile() or not 1<=member.size<=16000000: raise ValueError('invalid executable member')
            target=root/name
            with tar.extractfile(member) as src,target.open('xb') as dst: shutil.copyfileobj(src,dst)
            if sha(target)!=digest: raise ValueError('executable identity mismatch')
            target.chmod(0o500)
    fw=root/'input.fwsc'; shutil.copyfile(firmware,fw); fw.chmod(0o400)
    if sha(fw)!=firmware_sha: raise ValueError('firmware copy mismatch')
    (root/'inputs.json').write_text(json.dumps({'archive_sha256':ENGINE_SHA,'firmware_sha256':firmware_sha,'executables':MEMBERS},indent=2))
    return root/'fm1-live',fw

def export_snapshot(session_dir, destination):
    """Only a successfully closed session may export its virtual flash."""
    source,dest=Path(session_dir),Path(destination)
    record=json.loads((source/'rpc.json').read_text()); flash=source/'flash.bin'
    if record.get('exit')!=0 or not record.get('graceful'): raise ValueError('session not closed cleanly')
    if record.get('engine_sha256')!=LIVE_SHA or flash.stat().st_size!=FLASH_SIZE: raise ValueError('flash identity mismatch')
    dest.mkdir(mode=0o700,parents=True,exist_ok=False)
    target=dest/'flash.bin'; shutil.copyfile(flash,target); target.chmod(0o400)
    manifest={'schema':1,'engine_sha256':LIVE_SHA,'firmware_sha256':record['firmware_sha256'],'flash_sha256':sha(target),'size':FLASH_SIZE}
    (dest/'snapshot.json').write_text(json.dumps(manifest,indent=2)); return manifest

def restore_snapshot(snapshot_dir, destination, firmware_sha):
    source,target=Path(snapshot_dir),Path(destination)
    meta=json.loads((source/'snapshot.json').read_text()); flash=source/'flash.bin'
    if meta.get('schema')!=1 or meta.get('engine_sha256')!=LIVE_SHA or meta.get('firmware_sha256')!=firmware_sha: raise ValueError('snapshot identity mismatch')
    if meta.get('size')!=FLASH_SIZE or flash.stat().st_size!=FLASH_SIZE or sha(flash)!=meta.get('flash_sha256'): raise ValueError('snapshot integrity mismatch')
    with flash.open('rb') as src,target.open('xb') as dst: shutil.copyfileobj(src,dst)
    if sha(target)!=meta['flash_sha256']: raise ValueError('restore integrity mismatch')
    return meta
