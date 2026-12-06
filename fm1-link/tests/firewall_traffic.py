#!/usr/bin/env python3
"""Exercise the actual nftables rules with veth traffic in disposable namespaces.

Run as root inside a freshly created network namespace, never on a live AP.
"""
import os
import select
import socket
import subprocess
import sys
import threading
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from network.ap_lifecycle import guard_fingerprint

RULES=Path(__file__).resolve().parents[1]/"network/fm1-link.nft"
CHILD="""import socket,time
s=socket.socket()
s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
s.bind(('0.0.0.0',9091));s.listen(16)
print('ready',flush=True)
time.sleep(120)
"""
PROBE="""import socket,sys
try:
    with socket.create_connection((sys.argv[1],int(sys.argv[2])),timeout=0.8):
        pass
except OSError:
    sys.exit(7)
"""
UDP_SEND="""import socket,sys
with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
    s.bind((sys.argv[1],int(sys.argv[2])))
    s.sendto(b'fm1-test',(sys.argv[3],int(sys.argv[4])))
"""
UDP_RECV="""import socket,sys
with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
    s.bind((sys.argv[1],int(sys.argv[2])))
    s.settimeout(4)
    print('ready',flush=True)
    data,peer=s.recvfrom(1024)
    assert data==b'fm1-test' and peer==(sys.argv[3],int(sys.argv[4]))
"""

def run(*args):
    return subprocess.run(args,check=True,timeout=10,capture_output=True,text=True).stdout

def ns(pid,*args):
    return ("nsenter","-t",str(pid),"-n",*args)

def ready(p):
    if not select.select([p.stdout],[],[],5)[0] or p.stdout.readline().strip()!="ready":
        raise RuntimeError("namespace listener failed")

def child():
    p=subprocess.Popen(["unshare","--net",sys.executable,"-u","-c",CHILD],
                       stdout=subprocess.PIPE,text=True)
    try:ready(p)
    except BaseException:p.kill();p.wait();raise
    return p

def link(local,peer,process,server_addr,client_addr,network_gateway):
    run("ip","link","add",local,"type","veth","peer","name",peer)
    run("ip","link","set",peer,"netns",str(process.pid))
    run("ip","addr","add",server_addr+"/24","dev",local)
    run("ip","link","set",local,"up")
    run(*ns(process.pid,"ip","link","set","lo","up"))
    run(*ns(process.pid,"ip","addr","add",client_addr+"/24","dev",peer))
    run(*ns(process.pid,"ip","link","set",peer,"up"))
    run(*ns(process.pid,"ip","route","add","default","via",network_gateway))

def tcp(pid,host,port,allowed,label):
    prefix=ns(pid) if pid is not None else ()
    result=subprocess.run([*prefix,sys.executable,"-c",PROBE,host,str(port)],timeout=3)
    assert result.returncode==(0 if allowed else 7),(label,result.returncode)
    print("PASS "+label,flush=True)

def dhcp(client):
    # Unicast UDP with DHCP source/destination ports; not an actual lease negotiation.
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
        s.bind(("10.42.17.1",67));s.settimeout(2)
        run(*ns(client.pid,sys.executable,"-c",UDP_SEND,"10.42.17.2","68","10.42.17.1","67"))
        data,peer=s.recvfrom(1024)
        assert data==b"fm1-test" and peer==("10.42.17.2",68)
    p=subprocess.Popen(ns(client.pid,sys.executable,"-u","-c",UDP_RECV,"10.42.17.2","68","10.42.17.1","67"),
                       stdout=subprocess.PIPE,text=True)
    try:
        ready(p)
        run(sys.executable,"-c",UDP_SEND,"10.42.17.1","67","10.42.17.2","68")
        assert p.wait(timeout=5)==0
    finally:
        if p.poll() is None:p.kill();p.wait()
    print("PASS DHCPv4 UDP 68->67 and 67->68",flush=True)

def main():
    if os.geteuid()!=0 or os.readlink("/proc/self/ns/net")==os.readlink("/proc/1/ns/net"):
        raise RuntimeError("requires root in disposable network namespace")
    if run("ip","-o","link","show").count("\n")!=1 or "lo:" not in run("ip","-o","link","show"):
        raise RuntimeError("namespace must initially contain only loopback")
    children=[];listeners=[];loaded=False
    try:
        client=child();children.append(client)
        outside=child();children.append(outside)
        run("ip","link","set","lo","up")
        link("wlan0","client0",client,"10.42.17.1","10.42.17.2","10.42.17.1")
        link("uplink0","outside0",outside,"192.0.2.1","192.0.2.2","192.0.2.1")
        run("sysctl","-w","net.ipv4.ip_forward=1")
        for port in (8080,9090):
            s=socket.socket();s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            s.bind(("0.0.0.0",port));s.listen(16);listeners.append(s)
        checks=[
            (client.pid,"10.42.17.1",8080,True,"AP web"),
            (client.pid,"10.42.17.1",9090,False,"AP other local TCP"),
            (outside.pid,"10.42.17.1",8080,False,"uplink to AP web"),
            (client.pid,"192.0.2.2",9091,False,"AP to uplink forwarding"),
            (outside.pid,"10.42.17.2",9091,False,"uplink to AP forwarding"),
            (None,"10.42.17.2",9091,False,"local outbound TCP to AP client"),
            (outside.pid,"192.0.2.1",9090,True,"unrelated uplink TCP"),
        ]
        for pid,host,port,_,label in checks:tcp(pid,host,port,True,"baseline "+label)
        run("nft","-c","-f",str(RULES));run("nft","-f",str(RULES));loaded=True
        expected=guard_fingerprint(run)
        for pid,host,port,allowed,label in checks:tcp(pid,host,port,allowed,label+(" permitted" if allowed else " blocked"))
        dhcp(client)
        assert guard_fingerprint(run)==expected,"counter increments changed rule digest"
        print("PASS firewall fingerprint stable under traffic",flush=True)
        run("nft","add","rule","inet","fm1_link_guard","input","counter","accept")
        assert guard_fingerprint(run)!=expected,"changed rule not detected"
        print("PASS firewall fingerprint detects added rule",flush=True)
        print(run("nft","list","table","inet","fm1_link_guard"),flush=True)
        run("nft","delete","table","inet","fm1_link_guard");loaded=False
        for pid,host,port,_,label in checks:tcp(pid,host,port,True,"after removal "+label)
    finally:
        if loaded:subprocess.run(["nft","delete","table","inet","fm1_link_guard"],check=False)
        for s in listeners:s.close()
        for p in children:
            p.terminate();p.wait(timeout=5)
    print("PASS isolated firewall traffic matrix",flush=True)

if __name__=="__main__":main()
