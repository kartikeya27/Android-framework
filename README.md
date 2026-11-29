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

## Phase 3: device coverage and reliability

Build the independent commerce fixture (JDK 21, Gradle 8.11.1 and Android SDK 35):

```bash
gradle -p modern/fixture :app:assembleDebug
export APP_PATH="$PWD/modern/fixture/app/build/outputs/apk/debug/app-debug.apk"
export APP_READY_ID=login-title
export COMMERCE_FIXTURE=true
mvn -f modern/pom.xml -Pdevice verify
```

The synthetic commerce tests cover invalid login, cart add/remove, checkout and sign-out reset. CI runs this fixture independently on Android API 34 and 35. No proprietary application, network service or payments are used.
Settings navigation remains available for local system-app runs; it is skipped in commerce-fixture CI.

CI uploads device-specific reports and optional screen recordings from disposable synthetic test devices. Android recordings are limited to the initial 180 seconds; iOS recordings span the Appium script when supported. Recording is best effort and does not replace test results.

### Historical reliability

```bash
python3 -m unittest discover -s modern/scripts -p 'test_*.py'
python3 modern/scripts/history.py modern/history-input --output modern/history-summary.json
```

Place retained JUnit reports in `modern/history-input/<device>/<run-id>/`. Mixed pass/fail outcomes across distinct runs of the same device are flagged as **candidates**, not proof of flakiness (code changes can cause mixed results). A manual GitHub workflow collects recent retained device artifacts after the workflow is available on the default branch. Native XCTest result bundles are not included in this JUnit-based analyzer.

The independent vulnerability workflow resolves the modern Maven application and test dependency graph and queries the OSV database for known vulnerabilities. It fails if findings exist or the inventory/query cannot be verified, and uploads a JSON report. It does not require GitHub dependency graph settings. Build plugins, historical code and secrets are outside this scan. External device farms, LLM integration and historical proprietary regression parity are not claimed.

## Phase 4: evidence-based quality intelligence

The Python quality toolkit analyzes only aggregate JUnit-derived outcome counts. By default it produces deterministic hypotheses and recommended next checks. An optional local Ollama model adds unverified suggestions; raw logs, screenshots, credentials and test names are not sent. Output is advisory and never executes commands, modifies tests or overrides CI results.

```bash
python3 -m unittest discover -s modern/scripts -p 'test_*.py'
python3 modern/scripts/triage.py modern/target/surefire-reports --output modern/quality-summary.json
python3 modern/scripts/quality_ai.py modern/quality-summary.json --output modern/quality-analysis.json
```

For optional local inference, install Ollama from https://ollama.com/download, start its local service (127.0.0.1:11434), and install a small model such as `qwen2.5:3b`. Then:

```bash
ollama pull qwen2.5:3b
python3 modern/scripts/quality_ai.py modern/quality-summary.json --model qwen2.5:3b --output modern/quality-analysis.json
```

A model is invoked only when valid evidence contains failures; malformed or unavailable model responses retain deterministic results. Aggregate counts cannot establish exact root causes. CI runs without the model or any API key.

### Change-aware regression recommendations

```bash
python3 modern/scripts/regression_plan.py --platform android --base HEAD~1 --head HEAD --output modern/regression-plan.json
```

Optionally add `--history modern/history-summary.json` for historical mixed-outcome evidence. Unknown paths or build changes trigger full regression recommendations. The planner is advisory only and does not alter CI execution. Pull request CI publishes the plan, structured analysis, and underlying summary. Real Ollama execution requires a local installed model; CI tests its interface using a mock.
