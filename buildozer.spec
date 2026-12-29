[app]
title = Великий Супер-Акинатор
package.name = superakinator
package.domain = org.kola
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,txt,mp3,wav,ogg,json,ttf
version = 1.0.0
requirements = python3==3.11.5,hostpython3==3.11.5,kivy==2.3.0
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a
p4a.branch = release-2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
