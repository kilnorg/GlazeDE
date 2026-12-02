#!/bin/sh
# Point glazede/pspec.xml at a GitHub tarball of a ref already pushed to kilnorg/GlazeDE.
# Usage: packaging/kedilinux/refresh-archive.sh <tag-or-commit>
set -eu
ref=${1:?usage: refresh-archive.sh <tag-or-commit>}
url="https://github.com/kilnorg/GlazeDE/archive/${ref}.tar.gz"
dir=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
curl -fsSL "$url" -o "$tmp"
sha=$(shasum -a 1 "$tmp" 2>/dev/null | cut -d' ' -f1 || sha1sum "$tmp" | cut -d' ' -f1)
sed -i.bak -E "s|<Archive sha1sum=\"[^\"]*\" type=\"targz\">[^<]*</Archive>|<Archive sha1sum=\"${sha}\" type=\"targz\">${url}</Archive>|" "$dir/glazede/pspec.xml"
top=$(tar -tzf "$tmp" | head -1 | cut -d/ -f1)
sed -i.bak -E "s|^WorkDir = \".*\"|WorkDir = \"${top}\"|" "$dir/glazede/actions.py"
rm -f "$dir/glazede/pspec.xml.bak" "$dir/glazede/actions.py.bak"
echo "glazede/pspec.xml -> ${url} (sha1 ${sha}, WorkDir ${top})"
