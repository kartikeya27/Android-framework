package mobile;

import io.appium.java_client.AppiumDriver;
import io.appium.java_client.android.AndroidDriver;
import io.appium.java_client.android.options.UiAutomator2Options;
import java.net.MalformedURLException;
import java.time.Duration;
import java.util.concurrent.TimeUnit;
import java.nio.charset.StandardCharsets;

final class DeviceSession implements AutoCloseable {
    final AppiumDriver driver;

    DeviceSession(MobileConfig config) throws MalformedURLException {
        var options = new UiAutomator2Options()
            .setDeviceName(config.deviceName()).setUdid(config.udid());
        if (!config.appPath().isBlank()) {
            options.setApp(config.appPath());
        } else {
            options.setAppPackage("com.android.settings").setAppActivity(".Settings");
        }
        if ("true".equalsIgnoreCase(System.getenv("CI"))
                && config.udid().startsWith("emulator-")) {
            awaitDevice(config.udid());
        }
        driver = new AndroidDriver(config.server().toURL(), options);
        driver.manage().timeouts().implicitlyWait(Duration.ZERO);
    }

    // CI-only readiness gate. No retries of session creation or test assertions.
    private static void awaitDevice(String udid) {
        long deadline = System.nanoTime() + Duration.ofSeconds(60).toNanos();
        while (System.nanoTime() < deadline) {
            if ("device".equals(adb(udid, "get-state"))
                    && "1".equals(adb(udid, "shell", "getprop", "sys.boot_completed"))) {
                return;
            }
            try {
                Thread.sleep(2000);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException("Device readiness interrupted", e);
            }
        }
        throw new IllegalStateException("CI emulator did not become ready within 60 seconds: " + udid);
    }

    private static String adb(String udid, String... args) {
        var command = new java.util.ArrayList<>(java.util.List.of("adb", "-s", udid));
        command.addAll(java.util.List.of(args));
        Process process = null;
        try {
            process = new ProcessBuilder(command).redirectErrorStream(true).start();
            if (!process.waitFor(5, TimeUnit.SECONDS)) return "";
            if (process.exitValue() != 0) return "";
            return new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8).strip();
        } catch (java.io.IOException e) {
            throw new IllegalStateException("Unable to run adb readiness check", e);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("ADB readiness interrupted", e);
        } finally {
            if (process != null && process.isAlive()) process.destroyForcibly();
        }
    }

    @Override public void close() { driver.quit(); }
}
