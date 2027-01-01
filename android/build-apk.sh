#!/usr/bin/env bash
# Fabrica o APK do gitAtas com as ferramentas do Android SDK, sem Gradle.
set -euo pipefail
cd "$(dirname "$0")"

SDK="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-}}"
BUILD_TOOLS="$(ls -d "$SDK"/build-tools/*/ | sort -V | tail -1)"
PLATFORM="$(ls -d "$SDK"/platforms/android-*/ | sort -V | tail -1)"
ANDROID_JAR="${PLATFORM}android.jar"
echo "build-tools: $BUILD_TOOLS"
echo "platform: $PLATFORM"

rm -rf build && mkdir -p build/classes build/dex
javac -encoding utf8 -source 8 -target 8 -bootclasspath "$ANDROID_JAR" \
  -d build/classes src/com/gazire/gitatas/*.java
"$BUILD_TOOLS/d8" --lib "$ANDROID_JAR" --output build/dex \
  $(find build/classes -name '*.class')
"$BUILD_TOOLS/aapt2" compile --dir res -o build/res.zip
"$BUILD_TOOLS/aapt2" link -o build/gitAtas-unsigned.apk \
  -I "$ANDROID_JAR" --manifest AndroidManifest.xml build/res.zip \
  --min-sdk-version 26 --target-sdk-version 34
cd build/dex && zip -q ../gitAtas-unsigned.apk classes.dex && cd ../..
"$BUILD_TOOLS/zipalign" -f 4 build/gitAtas-unsigned.apk build/gitAtas-aligned.apk
if [ ! -f debug.keystore ]; then
  keytool -genkeypair -keystore debug.keystore -storepass android \
    -keypass android -alias gitatas -keyalg RSA -keysize 2048 \
    -validity 10000 -dname "CN=gitAtas, O=GAZIRE, C=BR"
fi
"$BUILD_TOOLS/apksigner" sign --ks debug.keystore --ks-pass pass:android \
  --key-pass pass:android --out gitAtas.apk build/gitAtas-aligned.apk
"$BUILD_TOOLS/apksigner" verify gitAtas.apk
ls -la gitAtas.apk
