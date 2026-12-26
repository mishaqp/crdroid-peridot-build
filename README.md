# crDroid Android 17 / POCO F6 (peridot) — experimental build setup

This independent build configuration refers to the upstream [crDroid 17 manifest](https://github.com/crdroidandroid/android/tree/17.0) and [peridot device configuration](https://github.com/crdroidandroid/android_device_xiaomi_peridot/tree/17.0). It does not modify the device configuration, grant root, publish proprietary files, or claim official affiliation.

The public GitHub workflow checks the eight device-specific source repositories plus the platform manifest and reports actual runner resources. It attempts an unchanged upstream build only if all configured resource and source checks pass; on a standard hosted runner, insufficient capacity will skip the build and produce a diagnostic report, not a ROM. A complete build requires a suitable Linux build host and legal access to proprietary device dependencies. Use the upstream dependencies and build instructions. On a dedicated, sufficiently sized host, set `ROM_WORKSPACE` to an existing empty workspace and run `bash scripts/build.sh`, after installing the upstream build prerequisites. The script saves the exact source manifest after sync and starts the upstream peridot build without custom patches.

Nothing produced by this experimental project is verified to boot on a physical phone.
