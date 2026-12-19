[app]
title = MemeHunter
package.name = memehunter
package.domain = org.memehunter
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt
version = 1.0
requirements = python3==3.12.10,hostpython3==3.12.10,kivy==2.3.0,cython==0.29.34,urllib3
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.archs = armeabi-v7a, arm64-v8a
android.allow_backup = True
android.logcat_filters = *:S
[buildozer]
log_level = 2
warn_on_root = 1
