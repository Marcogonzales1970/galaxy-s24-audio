[app]

# (str) Title of your application
title = Reproductor Audio Android

# (str) Package name
package.name = reproductoraudroid

# (str) Package domain (needed for android/ios packaging)
package.domain = org.reproductorapp

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,wav,mp3,m4a,dat,aac,ogg

# (str) Application versioning (method 1)
version = 1.0

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy==2.1.0,kivymd,plyer,android,pyjnius

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/data/presplash.png

# (str) Icon of the application
#icon.filename = %(source.dir)s/data/icon.png

# (str) Supported orientation (landscape, sensorLandscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE,RECORD_AUDIO,MODIFY_AUDIO_SETTINGS,WAKE_LOCK

# (int) Target Android API, should be as high as possible.
android.api = 31

# (int) Minimum API your APK will support.
android.minapi = 21

# (str) Android NDK version to use
android.ndk = 25b

# (str) Android SDK version to use
android.sdk = 31

# (str) Android entry point, default is ok for Kivy-based app
android.entrypoint = org.kivy.android.PythonActivity

# (str) Full name including package path of the Java class that implements Android Activity
android.activity_class_name = org.kivy.android.PythonActivity

# (str) Full name including package path of the Java class that implements Python Service
android.service_class_name = org.kivy.android.PythonService

# (str) Android app theme, default is ok for Kivy-based app
android.theme = @android:style/Theme.NoTitleBar

# (list) Pattern to whitelist for the whole project
android.whitelist_src =

# (str) Path to a custom whitelist file
android.whitelist =

# (str) Path to a custom blacklist file
android.blacklist =

# (list) List of Java .jar files to add to the libs so that pyjnius can access their classes. Don't add jars that you do not need, since extra jars can slow down the build process. Allows wildcards matching, for example:
# OUYA-ODK/libs/*.jar
android.add_jars =

# (list) List of Java files to add to the android project (can be java or a directory containing the files)
android.add_src =

# (list) Android AAR archives to add (currently works only with sdl2_gradle bootstrap)
android.gradle_dependencies =

# (list) Gradle repositories to add {can be necessary for some android.gradle_dependencies}
android.gradle_repositories =

# (list) packaging options to add
android.add_packaging_options =

# (list) Java classes to add as activities to the manifest.
android.add_activities =

# (str) OUYA Console category. Should be one of GAME or APP
android.ouya.category = APP

# (str) Filename of OUYA Console icon. It must be a 732x412 png image.
android.ouya.icon.filename =

# (str) XML file to include as an intent filters in <activity> tag
android.manifest.intent_filters =

# (str) launchMode to set for the main activity
android.manifest.launch_mode = standard

# (list) Android additional libraries to copy into libs/armeabi
android.add_libs_armeabi =

# (list) Android additional libraries to copy into libs/armeabi-v7a
android.add_libs_armeabi_v7a =

# (list) Android additional libraries to copy into libs/arm64-v8a
android.add_libs_arm64_v8a =

# (list) Android additional libraries to copy into libs/x86
android.add_libs_x86 =

# (list) Android additional libraries to copy into libs/x86_64
android.add_libs_x86_64 =

# (bool) Whether to compile in debug mode or not. This affects the optimization level.
debug = 1

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1

# (str) Path to build artifact storage, absolute or relative to spec file
build_dir = ./.buildozer

# (str) Path to build output (i.e. .apk, .ipa) storage
bin_dir = ./bin