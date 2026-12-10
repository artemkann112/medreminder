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

# === ЦЕЛЕВАЯ ВЕРСИЯ ANDROID — это и есть правка против Google Защиты ===
# Целевой API 34: приложение считается современным, блокировка снимается.
android.api = 34
# Минимальная версия: Android 7.0 и новее.
android.minapi = 24
# Только 64-битная архитектура — так было и раньше.
android.archs = arm64-v8a

# Разрешения: пока не нужны ни микрофон, ни уведомления.
android.permissions =

# Разрешаем Android сохранять данные приложения в резервных копиях.
android.allow_backup = True

# Автоматически принимать лицензии SDK при сборке.
android.accept_sdk_license = True

# Логи сборки в GitHub Actions: без этого при падении не видно причин.
log_level = 2
warn_on_root = 1


[buildozer]

log_level = 2
warn_on_root = 1
