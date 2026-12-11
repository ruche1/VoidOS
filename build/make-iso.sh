#!/bin/bash
# Build VoidOS live ISO from ./rootfs
set -e
cd "$(dirname "$0")"
R=rootfs
ISO=iso
OUT=${OUT:-VoidOS-0.4-amd64.iso}
rm -rf $ISO && mkdir -p $ISO/casper $ISO/boot/grub $ISO/.disk
KVER=$(ls $R/boot | sed -n 's/^vmlinuz-//p' | sort -V | tail -1)
cp $R/boot/vmlinuz-$KVER $ISO/casper/vmlinuz
cp $R/boot/initrd.img-$KVER $ISO/casper/initrd
echo "VoidOS 0.4 - amd64" > $ISO/.disk/info
mksquashfs $R $ISO/casper/filesystem.squashfs -noappend -comp xz -b 1M -Xbcj x86 -e boot/initrd.img boot/initrd.img.old boot/vmlinuz.old tmp/setup.sh
du -sx --block-size=1 $R | cut -f1 > $ISO/casper/filesystem.size
cat > $ISO/boot/grub/grub.cfg <<'EOF'
set timeout=4
set default=0
loadfont unicode
insmod all_video
insmod gfxterm
set gfxmode=auto
set gfxpayload=keep
terminal_output gfxterm
background_color "#070A17"
set color_normal=light-gray/black
set menu_color_normal=light-gray/black
set menu_color_highlight=black/brown

menuentry "VoidOS 0.4 — запуск" {
    linux /casper/vmlinuz boot=casper quiet splash locale=ru_RU.UTF-8 ---
    initrd /casper/initrd
}
menuentry "VoidOS 0.4 — безопасная графика" {
    linux /casper/vmlinuz boot=casper nomodeset quiet splash locale=ru_RU.UTF-8 ---
    initrd /casper/initrd
}
menuentry "VoidOS 0.4 — подробная загрузка" {
    linux /casper/vmlinuz boot=casper locale=ru_RU.UTF-8 ---
    initrd /casper/initrd
}
EOF
grub-mkrescue -o $OUT $ISO -- -volid VOIDOS_0_4
ls -la $OUT
