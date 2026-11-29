package mobile;

import io.appium.java_client.AppiumDriver;
import io.appium.java_client.android.AndroidDriver;
import io.appium.java_client.android.options.UiAutomator2Options;
import java.net.MalformedURLException;
import java.time.Duration;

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
        driver = new AndroidDriver(config.server().toURL(), options);
        driver.manage().timeouts().implicitlyWait(Duration.ZERO);
    }

    @Override public void close() { driver.quit(); }
}
