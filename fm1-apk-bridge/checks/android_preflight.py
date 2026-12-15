"""Read-only AVD preflight; never install, start, connect or use physical devices."""
import argparse
import json
import re
import shutil
import subprocess


def inspect(serial, *, adb=None, runner=subprocess.run):
    if not isinstance(serial,str) or not re.fullmatch(r'emulator-[0-9]{4,5}',serial):
        return dict(status='BLOCKED',reason='explicit_avd_serial_required')
    adb=adb or shutil.which('adb')
    if not adb:
        return dict(status='BLOCKED',reason='adb_not_found')
    def command(*args):
        p=runner([adb,'-s',serial,*args],capture_output=True,text=True,timeout=10,check=True)
        return p.stdout.strip()
    try:
        if command('get-state')!='device':
            return dict(status='BLOCKED',reason='avd_not_ready')
        if command('shell','getprop','ro.kernel.qemu')!='1':
            return dict(status='BLOCKED',reason='not_confirmed_emulator')
        if command('shell','getprop','sys.boot_completed')!='1':
            return dict(status='BLOCKED',reason='avd_boot_incomplete')
        api=command('shell','getprop','ro.build.version.sdk')
        abi=command('shell','getprop','ro.product.cpu.abi')
        if api not in ('31','35') or abi!='x86_64':
            return dict(status='BLOCKED',reason='outside_initial_avd_matrix',api=api,abi=abi)
        features=command('shell','pm','list','features').splitlines()
        if 'feature:android.software.midi' not in features:
            return dict(status='BLOCKED',reason='android_midi_feature_missing')
        return dict(status='AVD_PREFLIGHT_ONLY',serial=serial,api=int(api),abi=abi,midi_feature=True,apk_installed=False,virtual_midi_verified=False)
    except (OSError,subprocess.SubprocessError):
        return dict(status='BLOCKED',reason='adb_command_failed')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--serial',required=True)
    args=p.parse_args()
    result=inspect(args.serial)
    print(json.dumps(result,sort_keys=True))
    return 0 if result['status']=='AVD_PREFLIGHT_ONLY' else 2

if __name__=='__main__': raise SystemExit(main())
