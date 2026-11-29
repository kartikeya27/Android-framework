package mobile;

import org.testng.annotations.Test;
import static org.testng.Assert.assertTrue;

public class LaunchSmokeTest {
    @Test(groups = "device")
    public void launchesAndDisplaysExpectedScreen() throws Exception {
        var env = System.getenv();
        var config = MobileConfig.from(env);
        var marker = env.getOrDefault("APP_READY_ID", "");
        boolean customApp = !config.appPath().isBlank();
        if (customApp && marker.isBlank()) throw new IllegalArgumentException("APP_READY_ID required with APP_PATH");
        try (var session = new DeviceSession(config)) {
            try {
                assertTrue(new LaunchPage(session.driver).isReady(marker, customApp));
            } catch (Exception | AssertionError failure) {
                FailureEvidence.capture(session.driver, failure, !customApp);
                throw failure;
            }
        }
    }
}
