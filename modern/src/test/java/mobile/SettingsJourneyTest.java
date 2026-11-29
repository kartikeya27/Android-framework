package mobile;

import io.appium.java_client.AppiumBy;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.testng.SkipException;
import org.testng.annotations.Test;
import java.time.Duration;
import static org.testng.Assert.assertTrue;

public class SettingsJourneyTest {
    @Test(groups = "device")
    public void systemSettingsNavigation() throws Exception {
        var config = MobileConfig.from(System.getenv());
        if (!config.appPath().isBlank()) throw new SkipException("Settings journey requires the system app");
        try (var session = new DeviceSession(config)) {
            var wait = new WebDriverWait(session.driver, Duration.ofSeconds(30));
            try {
                By entry = AppiumBy.androidUIAutomator("new UiSelector().text(\"Network & internet\")");
                wait.until(ExpectedConditions.elementToBeClickable(entry)).click();
                By next = AppiumBy.androidUIAutomator("new UiSelector().text(\"Internet\")");
                assertTrue(wait.until(ExpectedConditions.visibilityOfElementLocated(next)).isDisplayed());
                session.driver.navigate().back();
                assertTrue(wait.until(ExpectedConditions.visibilityOfElementLocated(entry)).isDisplayed());
            } catch (Exception | AssertionError failure) {
                FailureEvidence.capture(session.driver, failure, true);
                throw failure;
            }
        }
    }
}
