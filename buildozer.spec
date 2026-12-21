[app]
title = MemeHunter
package.name = memehunter
package.domain = org.memehunter
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt
version = 1.0
requirements = python3==3.13.9,hostpython3==3.13.9,kivy==2.3.1,cython==3.0.11,urllib3,numpy==1.26.4,pandas==2.2.3
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.archs = armeabi-v7a, arm64-v8a
android.allow_backup = True
android.logcat_filters = *:S
p4a.branch = develop
[buildozer]
log_level = 2
warn_on_root = 0
android.ndk_api = 24
