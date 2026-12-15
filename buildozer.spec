[app]
title = MedReminder
package.name = medreminder
package.domain = org.test
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
source.exclude_exts = __pycache__,*.pyc
orientation = portrait

# Критически важные настройки для Android
android.api = 31
android.minapi = 21
android.ndk = 25b

# Разрешения: без WRITE_EXTERNAL_STORAGE приложение будет падать при сохранении данных
android.permissions = INTERNET, WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE

# Иконка и картинка (если есть в папке проекта, иначе можно удалить эти строки)
# icon.filename = %(source.dir)s/icon.png
# presplash.filename = %(source.dir)s/presplash.png

# Не указываем p4a.source_dir! GitHub Actions сам скачает нужную версию python-for-android.
# Указание пути здесь ломает сборку на сервере.

[buildozer]
log.level = 2
log.maxfiles = 100
