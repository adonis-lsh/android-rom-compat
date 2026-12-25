"""Order bookworm/bullseye lab networking modules by declared kernel dependencies."""
from pathlib import Path
import re,shutil,sys
def norm(s):return s.replace('-','_')
mods={norm(i.stem):i for i in Path('cache/bull/lib/modules').rglob('*.ko')}
seen=set()
def add(n):
    n=norm(n)
    if n in seen or n not in mods:return
    seen.add(n)
    f=mods[n]
    for d in re.findall(rb'\x00depends=([^\x00]*)',f.read_bytes()):
        for s in d.decode().split(','): add(s)
    shutil.copyfile(f,Path(sys.argv[1])/(n+'.ko'))
    print(n)
for n in 'ip_tables ip6_tables iptable_filter ip6table_filter iptable_raw ip6table_raw iptable_mangle ip6table_mangle iptable_nat ip6table_nat xt_conntrack xt_owner xt_mark xt_tcpudp xt_quota xt_comment xt_state xt_connmark xt_multiport xt_NFLOG xt_TCPMSS xt_bpf xt_limit xt_nat xt_REDIRECT xt_MASQUERADE ipt_REJECT ip6t_REJECT inet_diag tcp_diag udp_diag'.split():add(n)
