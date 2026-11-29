package mobile;

import java.net.URI;
import java.util.Map;

record MobileConfig(URI server, String udid, String deviceName, String appPath) {
    static MobileConfig from(Map<String, String> env) {
        URI server = URI.create(env.getOrDefault("APPIUM_URL", "http://127.0.0.1:4723"));
        if (!("http".equals(server.getScheme()) || "https".equals(server.getScheme()))
                || server.getHost() == null || server.getUserInfo() != null) {
            throw new IllegalArgumentException("APPIUM_URL must be an HTTP(S) URL without embedded credentials");
        }
        String udid = env.getOrDefault("DEVICE_UDID", "").strip();
        if (udid.isEmpty()) throw new IllegalArgumentException("DEVICE_UDID is required for device tests");
        return new MobileConfig(server, udid, env.getOrDefault("DEVICE_NAME", "Android"), env.getOrDefault("APP_PATH", ""));
    }
}
