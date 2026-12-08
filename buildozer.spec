[app]

# Название приложения
title = MedReminder

# Имя пакета (внутреннее, латиницей, без пробелов)
package.name = medreminder
package.domain = org.medreminder

# Исходники: вся папка репозитория
source.dir = .

# Какие файлы включать в пакет
source.include_exts = py,png,jpg,kv,atlas,ttf

# Версия — увеличивается при каждой новой сборке
version = 1.6

# Библиотеки
requirements = python3,kivy==2.3.0

# Заставка при запуске (пока грузится Python) и иконка на рабочем столе
presplash.filename = %(source.dir)s/splash.png
icon.filename = %(source.dir)s/icon.png

# Ориентация
orientation = portrait

# Полный экран
fullscreen = 1

# Закрепляем проверенную версию python-for-android:
# она ставит в приложение Python 3.11, под который Kivy 2.3.0 собирается.
# Свежий мастер ставит Python 3.14 — под него Kivy 2.3.0 не собирается.
p4a.branch = v2024.01.21
p4a.python_version = 3.11

# Разрешения Android (на будущее — экспорт файлов)
android.permissions = WRITE_EXTERNAL_STORAGE

# Версия Android: минимум 7.0, сборка под 64- и 32-битные телефоны
android.api = 31
android.minapi = 21
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True

#
# Строки ниже обычно менять не нужно
#

# (str) Кодировка исходников
source.encoding = utf-8

# (list) Файлы, которые НЕ включать в пакет
#source.exclude_exts = spec

# (list) Папки, которые НЕ включать в пакет
source.exclude_dirs = tests, bin, venv, .git, .github, .buildozer

# (str) Дополнительно к gradle
#android.gradle_extra_options =

# (str) Точка входа приложения
#android.entrypoint =

# (bool) Разрешить установку на SD-карту
android.allow_backup = False

[buildozer]

# (int) Уровень логов: 2 = подробный
log_level = 2

# (int) Показывать предупреждение, если запускается от root
warn_on_root = 1
