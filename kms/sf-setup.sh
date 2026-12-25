#!/bin/bash
set -eu
source ./env
mkdir -p cache/sf/extract
python3 kms/pie-sources.py | diff - logs/pie-sources.txt
if [ ! -f cache/sf/vendor.ext4 ]; then
 curl -fsSL https://dl.google.com/android/repository/sys-img/android/sys-img2-1.xml -o cache/sf/sdk.xml
 python3 kms/sdk-vendor.py | diff - logs/sf-sdk.txt
fi
echo 'aa9aba0e88b68a4e4d567084c9814f56a3260bd53619ff6029583830ba7155d4  cache/sf/vendor.ext4' |sha256sum -c -
[ -f cache/sf/extract/lib64/libhwminijail.so ] || debugfs -R 'rdump / cache/sf/extract' cache/sf/vendor.ext4
g++ -std=c++17 -include cstring -include algorithm -Ikms -Icache/sf/include kms/trie.cpp cache/sf/{trie_builder,trie_serializer,property_info_serializer,property_info_parser}.cpp -o cache/sf/trie
