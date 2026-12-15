[app]

title = MedReminder

package.name = medreminder
package.domain = org.artemkann112.medreminder

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf

version = 1.1

# Kivy 2.3.1: исправлена совместимость с новыми NDK-компиляторами
# (ошибка glShaderSource в cgl_gl.c, из-за неё падали сборки №40 и №41)
requirements = python3,kivy==2.3.1

orientation = portrait
fullscreen = 0

icon.filename = icon.png
presplash.filename = splash.png

android.api = 33
android.minapi = 24
android.archs = arm64-v8a

android.ndk = 26b

android.permissions =

android.allow_backup = True
android.accept_sdk_license = True

log_level = 2
warn_on_root = 1


[buildozer]

log_level = 2
warn_on_root = 1
