#!/bin/bash
# Android 9 IpConfigStore v3 Ethernet profile on the disposable copy only.
set -euo pipefail
source ./env
[[ $1 =~ ^/dev/shm/data\.[a-zA-Z0-9]+$ && $(stat -c %h "$1") = 1 && ! -L $1 && -O $1 ]]
d=$(mktemp -d /dev/shm/eth.XXXXXX)
trap 'rm -r "$d"' EXIT
python3 - "$d/conf" <<'PY'
import struct,sys
with open(sys.argv[1],'wb') as f:
 for value in (3,'ipAssignment','DHCP','proxySettings','STATIC','proxyHost','10.0.2.100','proxyPort',8080,'exclusionList','','id','eth0','eos'):
  f.write(struct.pack('>i',value) if isinstance(value,int) else struct.pack('>H',len(value))+value.encode('ascii'))
PY
path=/misc/ethernet/ipconfig.txt
debugfs -R "ea_get -f $d/context /misc/ethernet security.selinux" "$1"
test -s "$d/context"
if debugfs -R "stat $path" "$1" 2>/dev/null|grep -q Inode;then exit 1;fi
debugfs -w -f - "$1" <<CMD
write $d/conf $path
set_inode_field $path uid 1000
set_inode_field $path gid 1000
set_inode_field $path mode 0100600
ea_set -f $d/context $path security.selinux
CMD
debugfs -R "cat $path" "$1" |cmp - "$d/conf"
