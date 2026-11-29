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
    @Test(expectedExceptions = IllegalArgumentException.class)
    public void rejectsNonHttpServer() {
        MobileConfig.from(Map.of("DEVICE_UDID", "demo", "APPIUM_URL", "file:///tmp/appium"));
    }
    @Test public void trimsDeviceIdAndAcceptsRemoteHttps() {
        var c = MobileConfig.from(Map.of("DEVICE_UDID", " demo ", "APPIUM_URL", "https://example.test:443", "APP_PATH", "/tmp/demo"));
        assertEquals(c.udid(), "demo");
        assertEquals(c.server().getScheme(), "https");
        assertEquals(c.appPath(), "/tmp/demo");
    }
}
