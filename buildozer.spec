[app]
title = MedReminder
package.name = medreminder
package.domain = org.test
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
orientation = portrait
android.api = 31
android.minapi = 21
android.ndk = 25b
android.permissions = INTERNET, WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE
p4a.source_dir = /home/user/.buildozer/android/platform/python-for-android
# Если p4a.source_dir вызывает проблемы, просто удали эту строку, buildozer сам скачает нужное
