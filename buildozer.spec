[app]

title = MedReminder

package.name = medreminder
package.domain = org.artemkann112.medreminder

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf

version = 1.1

requirements = python3,kivy==2.3.0

orientation = portrait
fullscreen = 0

# Заставка и иконка. Если файла icon.png в репозитории нет —
# удалите следующую строку.
icon.filename = icon.png
presplash.filename = splash.png

# Целевой API 33: современный для Google Защиты
# и проверенно дружит со сборочным конвейером.
android.api = 33
android.minapi = 24
android.archs = arm64-v8a

# Закрепляем NDK r26b: свежий r28 ломает компиляцию SDL2/libwebp.
# Это и была причина двух последних красных сборок.
android.ndk = 26b

# Разрешения: пока не нужны ни микрофон, ни уведомления.
android.permissions =

# Разрешаем Android сохранять данные приложения в резервных копиях.
android.allow_backup = True

android.accept_sdk_license = True

log_level = 2
warn_on_root = 1


[buildozer]

log_level = 2
warn_on_root = 1
