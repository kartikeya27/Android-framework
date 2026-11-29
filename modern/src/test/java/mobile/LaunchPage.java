package mobile;

import io.appium.java_client.AppiumDriver;
import io.appium.java_client.AppiumBy;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import java.time.Duration;

record LaunchPage(AppiumDriver driver) {
    boolean isReady(String accessibilityId, boolean customApp) {
        By marker = customApp || !accessibilityId.isBlank()
            ? AppiumBy.accessibilityId(accessibilityId)
            : AppiumBy.androidUIAutomator("new UiSelector().textMatches(\"(?i)settings\")");
        return new WebDriverWait(driver, Duration.ofSeconds(30))
            .until(ExpectedConditions.visibilityOfElementLocated(marker)).isDisplayed();
    }
}
