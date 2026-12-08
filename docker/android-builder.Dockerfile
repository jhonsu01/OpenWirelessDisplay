# Imagen reproducible para compilar el APK de OpenWirelessDisplay.
# Mismo toolchain que el CI de GitHub Actions: JDK 17 + Android SDK (platform 34, build-tools 34.0.0).
# Uso: execution/build_apk_docker.ps1 (construye la imagen la primera vez y compila).
FROM eclipse-temurin:17-jdk-jammy

ARG CMDLINE_TOOLS=11076708
ENV ANDROID_HOME=/opt/android-sdk \
    ANDROID_SDK_ROOT=/opt/android-sdk
ENV PATH=$PATH:/opt/android-sdk/cmdline-tools/latest/bin:/opt/android-sdk/platform-tools

RUN apt-get update \
 && apt-get install -y --no-install-recommends unzip wget \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p "$ANDROID_HOME/cmdline-tools" \
 && wget -q "https://dl.google.com/android/repository/commandlinetools-linux-${CMDLINE_TOOLS}_latest.zip" -O /tmp/ct.zip \
 && unzip -q /tmp/ct.zip -d "$ANDROID_HOME/cmdline-tools" \
 && mv "$ANDROID_HOME/cmdline-tools/cmdline-tools" "$ANDROID_HOME/cmdline-tools/latest" \
 && rm /tmp/ct.zip \
 && yes | sdkmanager --licenses > /dev/null \
 && sdkmanager "platforms;android-34" "build-tools;34.0.0" "platform-tools"

WORKDIR /work
