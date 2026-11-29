package mobile;

import org.testng.annotations.Test;
import java.util.Map;
import static org.testng.Assert.*;

public class MobileConfigTest {
    @Test public void defaultsToLocalServer() {
        var c = MobileConfig.from(Map.of("DEVICE_UDID", "demo"));
        assertEquals(c.server().toString(), "http://127.0.0.1:4723");
        assertEquals(c.udid(), "demo");
        assertEquals(c.appPath(), "");
    }
    @Test(expectedExceptions = IllegalArgumentException.class)
    public void rejectsMissingDevice() { MobileConfig.from(Map.of()); }
    @Test(expectedExceptions = IllegalArgumentException.class)
    public void rejectsCredentialsInUrl() {
        MobileConfig.from(Map.of("DEVICE_UDID", "demo", "APPIUM_URL", "http://user:password@localhost:4723"));
    }
}
