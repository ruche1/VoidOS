#!/bin/bash
# Pack overlay/ into updates/voidos-<version>.tar.gz and write updates/latest.json.
# Runs in GitHub Actions after every change to overlay/.
set -e
cd "$(dirname "$0")/.."
python3 tools/gen-icons.py overlay
python3 tools/gen-appicons.py overlay
python3 tools/gen-aurorae.py overlay
python3 tools/gen-kde.py overlay
python3 tools/gen-plasma.py overlay
python3 tools/gen-gtk-light.py overlay
python3 tools/gen-wallpapers.py overlay
python3 tools/gen-liquid.py overlay || echo 'liquid wallpapers skipped'
python3 tools/gen-plymouth.py overlay || echo 'boot splash skipped'
find overlay -type d -exec chmod 755 {} +
find overlay -type f -exec chmod 644 {} +
chmod 755 overlay/usr/bin/* overlay/usr/libexec/voidos/*
VER=$(cat overlay/usr/share/voidos/version)
NOTES="$(cat notes.txt 2>/dev/null || echo "${1:-Обновление VoidOS $VER}")"
# 0.4+ lives on the Plasma base; old 0.3 (labwc) systems keep reading updates/latest.json
CH=updates/plasma
BASE="${VOIDOS_UPDATE_BASE:-https://raw.githubusercontent.com/ruche1/VoidOS/main/$CH}"
mkdir -p $CH
rm -f $CH/voidos-*.tar.gz
TAR=$CH/voidos-$VER.tar.gz
tar --owner=0 --group=0 --numeric-owner --sort=name --mtime='2026-01-01' -czf "$TAR" -C overlay ./etc ./usr
SUM=$(sha256sum "$TAR" | cut -d' ' -f1)
jq -n --arg v "$VER" --arg t "$BASE/voidos-$VER.tar.gz" --arg s "$SUM" --arg n "$NOTES" \
   '{version:$v, tarball:$t, sha256:$s, notes:$n}' > $CH/latest.json
cat $CH/latest.json
