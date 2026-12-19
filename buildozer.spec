[app]
title = MemeHunter
package.name = memehunter
package.domain = org.memehunter
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt
version = 1.0
requirements = python3,requests,charset-normalizer==2.1.1
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.archs = arm64-v8a
android.allow_backup = True
android.logcat_filters = *:S
p4a.local_recipes = ./p4a-recipes
[buildozer]
log_level = 2
warn_on_root = 1
