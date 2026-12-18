[app]
title = MemeHunter
package.name = memehunter
package.domain = org.memehunter
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt
version = 1.0
requirements = python3,requests
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.archs = arm64-v8a
android.allow_backup = True
android.logcat_filters = *:S
android.sdk_path = /home/faramarz_ebrahimi/.buildozer/android/platform/android-sdk
android.ndk_path = /home/faramarz_ebrahimi/.buildozer/android/platform/android-ndk-r28c
android.skip_update = True
[buildozer]
log_level = 2
warn_on_root = 1
