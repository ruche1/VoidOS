#!/usr/bin/env python3
"""Give the bundled KDE apps VoidOS names and icons (run at build time against the rootfs).

Writes copies of their launchers to /usr/local/share/applications, which comes before
/usr/share/applications, keeping MimeType/Exec so file associations still work.
Usage: make-app-overrides.py ROOTFS OVERLAY
"""
import os, re, sys
ROOTFS, OVERLAY = sys.argv[1], sys.argv[2]
SRC = os.path.join(ROOTFS, 'usr/share/applications')
DST = os.path.join(OVERLAY, 'usr/local/share/applications')
os.makedirs(DST, exist_ok=True)
APPS = '/usr/share/voidos/apps'

# id: (name, generic name, icon) — None name = hide from menus and Launchpad
MAP = {
    'org.kde.dolphin':             ('Файлы', 'Файловый менеджер', 'files'),
    'org.kde.konsole':             ('Терминал', 'Командная строка', 'terminal'),
    'org.kde.kcalc':               ('Калькулятор', 'Калькулятор', 'calculator'),
    'org.kde.kwrite':              ('Текст', 'Текстовый редактор', 'text'),
    'org.kde.plasma-systemmonitor': ('Мониторинг', 'Процессы и нагрузка', 'monitor'),
    'org.kde.spectacle':           ('Снимок экрана', 'Скриншоты и запись экрана', 'screenshot'),
    'org.kde.gwenview':            ('Фото', 'Просмотр изображений', 'photos'),
    'org.kde.ark':                 ('Архивы', 'Работа с архивами', 'archives'),
    'org.kde.bluedevilwizard':     ('Bluetooth', 'Добавить устройство Bluetooth', 'bluetooth'),
    'org.kde.plasma.emojier':      ('Эмодзи', 'Выбор эмодзи', 'emoji'),
    'org.kde.kate':                (None, None, None),
    'kvantummanager':              (None, None, None),
    'systemsettings':              (None, None, None),
    'org.kde.bluedevilsendfile':   (None, None, None),
}

for app, (name, generic, icon) in MAP.items():
    path = os.path.join(SRC, app + '.desktop')
    if not os.path.exists(path):
        print('skip', app)
        continue
    out, section = [], ''
    for line in open(path, encoding='utf-8').read().splitlines():
        if line.startswith('['):
            section = line
        # keep English and Russian only
        if re.match(r'^[A-Za-z0-9-]+\[[^\]]+\]=', line) and not re.match(r'^[A-Za-z0-9-]+\[ru\]=', line):
            continue
        if line.startswith('#') or line.startswith('X-KDE-Shortcuts'):
            continue
        if section == '[Desktop Entry]' and name:
            if re.match(r'^Name(\[ru\])?=', line):
                line = line.split('=', 1)[0] + '=' + name
            elif re.match(r'^GenericName(\[ru\])?=', line):
                line = line.split('=', 1)[0] + '=' + generic
            elif re.match(r'^Comment(\[ru\])?=', line):
                line = line.split('=', 1)[0] + '=' + generic
            elif line.startswith('Icon='):
                line = f'Icon={APPS}/{icon}.svg'
        out.append(line)
        if section == '[Desktop Entry]' and line == '[Desktop Entry]' and not name:
            out.append('NoDisplay=true')
    open(os.path.join(DST, app + '.desktop'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('wrote', app, '→', name or 'hidden')
