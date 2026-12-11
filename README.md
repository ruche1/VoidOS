# VoidOS

VoidOS — ядро Linux (из Ubuntu 24.04) плюс собственная оболочка:

- `overlay/usr/bin/voidos-shell` — верхняя панель, док и меню приложений (Python, GTK3, gtk-layer-shell)
- `overlay/usr/bin/voidos-greeter` — экран входа (работает через greetd + cage)
- `overlay/usr/bin/voidos-store` — Магазин приложений поверх Flatpak/Flathub
- `overlay/usr/bin/voidos-browser` — браузер на WebKitGTK
- `overlay/usr/bin/voidos-installer` — установщик на диск
- `overlay/usr/bin/voidos-updater` — центр обновлений
- `overlay/usr/bin/voidos-session` — запуск сеанса (композитор labwc)
- `overlay/usr/share/themes/VoidOS` — оформление окон и приложений
- `overlay/usr/share/plymouth/themes/voidos` — экран загрузки
- `overlay/etc/xdg/labwc` — горячие клавиши и автозапуск
- `tools/gen-icons.py` — генерация иконок

## Сборка ISO (на Ubuntu 24.04, от root)

    apt install mmdebstrap grub-pc-bin grub-efi-amd64-bin mtools xorriso squashfs-tools
    mmdebstrap --variant=minbase --components=main,restricted,universe \
      --include="$(cat build/packages.txt)" --aptopt='APT::Install-Recommends "false"' noble rootfs build/sources.list
    python3 tools/gen-icons.py overlay
    cp -a overlay/. rootfs/
    # затем в chroot: locale-gen, systemctl enable greetd NetworkManager,
    # update-alternatives для default.plymouth, update-initramfs -u
    build/make-iso.sh

## Горячие клавиши

- Super + Пробел — меню приложений
- Super + Enter — терминал
- Super + E — проводник
- Super + Q — закрыть окно
- Alt + Shift — смена раскладки (EN/RU)

## Обновления

GitHub Actions (`.github/workflows/update.yml`) после каждого изменения в `overlay/` собирает `updates/voidos-<версия>.tar.gz` и `updates/latest.json`. Установленная VoidOS проверяет `latest.json` и предлагает обновиться, когда номер в `overlay/usr/share/voidos/version` становится новее установленного.
