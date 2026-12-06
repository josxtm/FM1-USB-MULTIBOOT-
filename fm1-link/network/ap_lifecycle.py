#!/usr/bin/env python3
"""Dedicated FM1-LINK AP lifecycle. Run only on a commissioned SD as root."""
import argparse
import fcntl
import hashlib
import json
import os
import subprocess
import uuid
from pathlib import Path

TABLE = 'fm1_link_guard'
INTERFACE = 'wlan0'
ADDRESS = '10.42.17.1'
RULES = '/opt/fm1-link/network/fm1-link.nft'
UUID_FILE = '/etc/fm1-link/ap.uuid'
LOCK = '/run/lock/fm1-link-ap.lock'

def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=40, env={**os.environ, "LC_ALL": "C"}).stdout.strip()

def probe(*args):
    return subprocess.run(args,check=True,capture_output=True,text=True,timeout=3,
                          env={**os.environ,"LC_ALL":"C"}).stdout.strip()

def guard_fingerprint(command):
    """Fingerprint ordered kernel rule expressions, excluding runtime counters/handles."""
    data=json.loads(command('nft','-j','list','table','inet',TABLE))
    entries=data['nftables']
    if not isinstance(entries,list):raise ValueError('invalid firewall JSON')
    def clean(value):
        if isinstance(value,list):return [clean(v) for v in value]
        if not isinstance(value,dict):return value
        result={}
        for key,val in value.items():
            if key=='handle':continue
            if key=='counter' and isinstance(val,dict):
                val={k:v for k,v in val.items() if k not in ('packets','bytes')}
            result[key]=clean(val)
        return result
    objects=[clean(e) for e in entries if isinstance(e,dict) and 'metainfo' not in e]
    if not objects or not any(e.get('table',{}).get('name')==TABLE for e in objects):
        raise RuntimeError('missing firewall table')
    return hashlib.sha256(json.dumps(objects,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def verify_guard(command,ident,expected):
    verify_live(command,ident)
    if guard_fingerprint(command)!=expected:
        raise RuntimeError('firewall rules changed')

def contain(command,ident):
    """Deactivate only our AP; retain the suspect table for local inspection."""
    if active_uuid(command)==ident:
        command('nmcli','--wait','20','connection','down','uuid',ident)
    if active_uuid(command)==ident:
        raise RuntimeError('owned AP remains active')

def profile_id(path=UUID_FILE):
    return str(uuid.UUID(Path(path).read_text().strip()))

def table_exists(command):
    return f'table inet {TABLE}' in [line.strip() for line in command('nft', 'list', 'tables').splitlines()]

def active_uuid(command):
    rows = command('nmcli', '-t', '-f', 'UUID,DEVICE', 'connection', 'show', '--active').splitlines()
    matches = [line.split(':', 1)[0] for line in rows if line.endswith(':' + INTERFACE)]
    if len(matches) > 1:
        raise RuntimeError('Ambiguous active WLAN connections')
    return str(uuid.UUID(matches[0])) if matches else None

def verify_profile(command, ident):
    fields = {
        'connection.id': 'FM1-LINK',
        'connection.interface-name': INTERFACE,
        'connection.autoconnect': 'no',
        '802-11-wireless.mode': 'ap',
        '802-11-wireless.ssid': 'FM1-LINK',
        '802-11-wireless-security.key-mgmt': 'wpa-psk',
        'ipv4.method': 'shared',
        'ipv4.addresses': ADDRESS + '/24',
        'ipv4.never-default': 'yes',
        'ipv6.method': 'disabled',
    }
    for key, expected in fields.items():
        if command('nmcli', '-g', key, 'connection', 'show', 'uuid', ident) != expected:
            raise RuntimeError('Unexpected NetworkManager profile field: ' + key)

def verify_live(command, ident):
    if not table_exists(command) or active_uuid(command) != ident:
        raise RuntimeError('AP or firewall missing')
    data = json.loads(command('ip', '-j', '-4', 'addr', 'show', 'dev', INTERFACE))
    addresses = [(a.get('local'), a.get('prefixlen')) for d in data for a in d.get('addr_info', [])]
    if (ADDRESS, 24) not in addresses:
        raise RuntimeError('AP address missing')

def down(command, ident):
    # Never remove the guard if the AP may still be active or state is unknown.
    current = active_uuid(command)
    if current == ident:
        command('nmcli', '--wait', '20', 'connection', 'down', 'uuid', ident)
    if active_uuid(command) is not None:
        raise RuntimeError('wlan0 is active; retain firewall and inspect locally')
    if table_exists(command):
        command('nft', 'delete', 'table', 'inet', TABLE)

def up(command, ident, rules=RULES, capture=False):
    verify_profile(command, ident)
    if active_uuid(command) is not None:
        raise RuntimeError('wlan0 is not free; no network changes made')
    if table_exists(command):
        raise RuntimeError('Firewall table already exists; inspect locally')
    command('nft', '-c', '-f', rules)
    command('nft', '-f', rules)
    try:
        fingerprint=guard_fingerprint(command) if capture else None
        command('nmcli', '--wait', '25', 'connection', 'up', 'uuid', ident, 'ifname', INTERFACE)
        verify_live(command, ident)
        if capture and guard_fingerprint(command)!=fingerprint:
            raise RuntimeError('firewall changed during activation')
        return fingerprint
    except Exception:
        try:
            down(command, ident)
        except Exception as exc:
            raise RuntimeError('AP startup failed; firewall retained, inspect locally') from exc
        raise

def locked(action, command, ident, lock_path=LOCK, rules=RULES, capture=False):
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if action == 'up': return up(command, ident, rules, capture)
        else: {'down': down, 'check': verify_live}[action](command, ident)
    finally:
        os.close(fd)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('up', 'down', 'check'))
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.error('requires root on dedicated commissioned SD')
    locked(args.action, run, profile_id())

if __name__ == '__main__':
    main()
