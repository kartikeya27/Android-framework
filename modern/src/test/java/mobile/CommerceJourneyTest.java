package mobile;

import io.appium.java_client.AppiumBy;
import io.appium.java_client.android.AndroidDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.testng.SkipException;
import org.testng.annotations.Test;
import java.time.Duration;
import static org.testng.Assert.*;

public class CommerceJourneyTest {
    private void scenario(java.util.function.Consumer<AndroidDriver> test) throws Exception {
        if (!"true".equalsIgnoreCase(System.getenv("COMMERCE_FIXTURE"))) {
            throw new SkipException("Requires the synthetic commerce fixture APK");
        }
        var config = MobileConfig.from(System.getenv());
        if (config.appPath().isBlank()) throw new IllegalArgumentException("APP_PATH required");
        try (var session = new DeviceSession(config)) {
            try { test.accept((AndroidDriver) session.driver); }
            catch (Exception | AssertionError failure) {
                FailureEvidence.capture(session.driver, failure, true);
                throw failure;
            }
        }
    }

    private WebElement visible(AndroidDriver driver, String id) {
        return new WebDriverWait(driver, Duration.ofSeconds(20))
            .until(ExpectedConditions.visibilityOfElementLocated(AppiumBy.accessibilityId(id)));
    }

    private void login(AndroidDriver driver, String password) {
        visible(driver, "username").sendKeys("demo");
        visible(driver, "password").sendKeys(password);
        if (driver.isKeyboardShown()) driver.hideKeyboard();
        visible(driver, "sign-in").click();
    }

    @Test(groups = "device")
    public void rejectsInvalidLogin() throws Exception {
        scenario(driver -> {
            login(driver, "wrong");
            assertEquals(visible(driver, "login-error").getText(), "Invalid demo credentials");
        });
    }

    @Test(groups = "device")
    public void cartAndCheckout() throws Exception {
        scenario(driver -> {
            login(driver, "demo");
            assertTrue(visible(driver, "catalog").isDisplayed());
            assertFalse(visible(driver, "checkout").isEnabled());
            visible(driver, "add-item").click();
            visible(driver, "add-item").click();
            assertEquals(visible(driver, "cart-count").getText(), "Cart: 2");
            visible(driver, "remove-item").click();
            assertEquals(visible(driver, "cart-count").getText(), "Cart: 1");
            visible(driver, "checkout").click();
            assertTrue(visible(driver, "confirmation").isDisplayed());
            assertEquals(visible(driver, "cart-count").getText(), "Cart: 0");
        });
    }

    @Test(groups = "device")
    public void signOutClearsCart() throws Exception {
        scenario(driver -> {
            login(driver, "demo");
            visible(driver, "add-item").click();
            visible(driver, "sign-out").click();
            login(driver, "demo");
            assertEquals(visible(driver, "cart-count").getText(), "Cart: 0");
        });
    }
}
