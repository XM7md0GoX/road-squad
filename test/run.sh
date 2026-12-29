#!/bin/bash
# starts one virtual phone and runs the test on it: run.sh <Android API number>
API=$1; OUT=$PWD/out; mkdir -p "$OUT"; exec > >(tee "$OUT/run.log") 2>&1
export ANDROID_HOME=${ANDROID_HOME:-/usr/local/lib/android/sdk}; export PATH=$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH
BT=$(ls -d $ANDROID_HOME/build-tools/* | sort -V | tail -1); echo "== Android's own checks of the app file, tools $(basename $BT)"
for f in test/*.apk; do echo "-- $f"; $BT/apksigner verify --verbose --print-certs "$f" 2>&1 | grep -v "^WARNING" | head -20; $BT/aapt2 dump badging "$f" 2>&1 | head -30; $BT/zipalign -c -v 4 "$f" | tail -1; done
echo "== installing Android $API"; IMG="system-images;android-$API;google_apis;x86_64"
yes | sdkmanager --licenses > /dev/null 2>&1; sdkmanager --install emulator platform-tools "$IMG" 2>&1 | grep -v "^\[" | tail -5
echo no | avdmanager create avd --force -n phone -k "$IMG" -d pixel_5 2>&1 | tail -2
C=$(find ~/.android ~/.config/.android -name config.ini -path '*phone*' 2>/dev/null | head -1); echo "config: $C"; printf 'hw.ramSize=4096\nhw.cpu.ncore=4\nhw.keyboard=yes\ndisk.dataPartition.size=4096M\n' >> "$C"
AVD_HOME=$(dirname $(dirname "$C")); export ANDROID_AVD_HOME=$AVD_HOME
nohup emulator -avd phone -no-window -gpu swiftshader_indirect -no-snapshot -noaudio -no-boot-anim -camera-back none -camera-front none > "$OUT/emulator.log" 2>&1 &
timeout 240 adb wait-for-device; for i in $(seq 1 240); do [ "$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && break; sleep 2; done; echo "started after about $((i*2)) s: $(adb shell getprop ro.build.fingerprint)"
sleep 8; adb shell settings put global hide_error_dialogs 1; adb shell input keyevent 82; adb shell svc power stayon true
pip install -q websocket-client 2>&1 | tail -1 || pip install -q --break-system-packages websocket-client
python3 test/${SCRIPT:-phone.py} "$OUT" "$API"; echo "test ended with $?"
adb logcat -d -v time > /tmp/all.log 2>/dev/null; grep -iE "roadsquad|chromium|AndroidRuntime|FATAL|webview|VerifyError|ActivityTaskManager.*(road|ANR)" /tmp/all.log | grep -viE "chatty|finsky" | tail -400 > "$OUT/logcat.txt"
adb emu kill; sleep 2
