[app]
title = MemeHunter
package.name = memehunter
package.domain = org.memehunter
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt
version = 1.0
requirements = python3,requests,charset-normalizer==2.1.1,urllib3,idna,certifi
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.archs = arm64-v8a
android.allow_backup = True
android.logcat_filters = *:S
[buildozer]
log_level = 2
warn_on_root = 1
android.pip_args = --no-binary charset-normalizer
