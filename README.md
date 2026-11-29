# Android Mobile Quality Framework

A Java 21 / Appium / TestNG automation project for Android, using the UiAutomator2 driver and W3C capabilities. The historical framework remains in the repository root; the independently buildable modernization is in `modern/`. It does not use the legacy internal services package or application binaries.

## Build and configuration tests

```bash
mvn -f modern/pom.xml verify
```

Requires JDK 21 and Maven 3.9+. The default build compiles device tests but executes only configuration tests. GitHub Actions uploads Surefire reports. Device tests are opt-in locally. Pull requests and manual workflows also schedule an isolated device job; inspect its result before treating it as verified.

## Device smoke test

Install a compatible Appium 3 release, Node.js 22.12+ and the UiAutomator2 driver. Install Android SDK platform-tools and start an English-language emulator; use adb devices to find its UDID.

```bash
npm install -g appium@3
appium driver install uiautomator2@6.0.0
appium
```

In another terminal:

```bash
export DEVICE_UDID='<device-udid>'
mvn -f modern/pom.xml -Pdevice verify
```

By default this opens system Settings and checks a visible marker. For an authorized demo app, set APP_PATH to its APK path on the Appium host and APP_READY_ID to a known accessibility identifier. APPIUM_URL and DEVICE_NAME are optional.

## Design and scope

- Validated environment configuration, typed driver options, explicit waits and automatic session cleanup.
- Independent configuration tests plus an opt-in device smoke test.
- CI compilation and test artifacts; no embedded credentials.
- Historical commerce cases are not migrated yet. Parallel sessions, device farms, broader commerce regression coverage and native platform tests are follow-up work.
- Run only on authorized test devices. Do not reuse historical proprietary apps or credentials.

Dependency versions are deliberately pinned to a compatible Appium Java client and Selenium pair.

## Quality evidence

The default build includes five configuration tests. Device mode adds launch and system Settings navigation tests (English-language device). Allure raw results and generated HTML reports are uploaded by CI alongside Surefire reports. Set `CAPTURE_DEVICE_EVIDENCE=true` only for authorized synthetic devices to enable screenshot collection; it is disabled locally by default. CI uses a clean emulator or simulator and retains device evidence for seven days. The server log may contain synthetic device metadata. The device workflow is not a guarantee of success until its run passes.
