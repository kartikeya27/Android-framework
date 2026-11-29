package mobile;

import io.appium.java_client.AppiumDriver;
import io.qameta.allure.Allure;
import org.openqa.selenium.OutputType;
import java.io.ByteArrayInputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;

final class FailureEvidence {
    private FailureEvidence() {}
    static void capture(AppiumDriver driver, Throwable original, boolean synthetic) {
        // Never capture an arbitrary app unless explicitly opted in.
        if (!synthetic && !"true".equalsIgnoreCase(System.getenv("CAPTURE_DEVICE_EVIDENCE"))) return;
        try {
            byte[] image = driver.getScreenshotAs(OutputType.BYTES);
            Path folder = Path.of("target", "device-evidence");
            Files.createDirectories(folder);
            Files.write(folder.resolve(UUID.randomUUID() + ".png"), image);
            Allure.addAttachment("Failure screenshot", "image/png", new ByteArrayInputStream(image), ".png");
        } catch (Exception e) {
            original.addSuppressed(e);
        }
    }
}
