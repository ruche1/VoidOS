#!/bin/bash
# Pack overlay/ into updates/voidos-<version>.tar.gz and write updates/latest.json.
# Runs in GitHub Actions after every change to overlay/.
set -e
cd "$(dirname "$0")/.."
python3 tools/gen-icons.py overlay
find overlay -type d -exec chmod 755 {} +
find overlay -type f -exec chmod 644 {} +
chmod 755 overlay/usr/bin/* overlay/usr/libexec/voidos/*
VER=$(cat overlay/usr/share/voidos/version)
NOTES="${1:-Обновление VoidOS $VER}"
BASE="${VOIDOS_UPDATE_BASE:-https://raw.githubusercontent.com/ruche1/VoidOS/main/updates}"
mkdir -p updates
rm -f updates/voidos-*.tar.gz
TAR=updates/voidos-$VER.tar.gz
tar --owner=0 --group=0 --numeric-owner --sort=name --mtime='2026-01-01' -czf "$TAR" -C overlay ./etc ./usr
SUM=$(sha256sum "$TAR" | cut -d' ' -f1)
jq -n --arg v "$VER" --arg t "$BASE/voidos-$VER.tar.gz" --arg s "$SUM" --arg n "$NOTES" \
   '{version:$v, tarball:$t, sha256:$s, notes:$n}' > updates/latest.json
cat updates/latest.json
