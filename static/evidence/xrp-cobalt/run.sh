#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=${WORKDIR:-"$PWD/.build"}
mkdir -p "$work"
work=$(cd "$work" && pwd)
rev=46b241ace8b30d9c9775d60ffba7d24b21903896
archive=$work/rippled-$rev.tar.gz
case ${1:-all} in
    run) shift; exec "$work/overlap" "$@" ;;
    build|all) ;;
    *) echo "usage: $0 [build|run]" >&2; exit 2 ;;
esac
if [[ ! -f $archive ]]; then
    curl -fsSL --retry 3 "https://codeload.github.com/XRPLF/rippled/tar.gz/$rev" -o "$archive.part"
    mv "$archive.part" "$archive"
fi
echo "50a46a2b26b189fb9d5ce10e0863bcef2f49d57d61451b5dd31e115ea0995a43  $archive" | sha256sum -c - >&2
# Always extract fresh sources so a modified working tree cannot enter the build.
src=$(mktemp -d "$work/src.XXXXXXXX")
trap 'rm -rf "$src"' EXIT
tar -xzf "$archive" -C "$src" --strip-components=1
# Compile only the CSF test and the upstream definitions its headers require.
# Let the linker discard unrelated functions (e.g. filesystem logging).
"${CXX:-g++}" -std=c++20 -O2 -ffunction-sections -fdata-sections \
    -I"$src/src" -I"$src/include" -Wl,--gc-sections standalone.cpp \
    -lboost_container -lxxhash -o "$work/overlap"
if [[ ${1:-all} == all ]]; then
    "$work/overlap"
fi
