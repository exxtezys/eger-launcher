package test;

import com.elium.launcher.Config;

import java.nio.file.Files;
import java.nio.file.Path;

/** Порт из старых настроек не должен перекрывать новый адрес сервера. */
public final class ServerOverrideTest {
    public static void main(String[] args) throws Exception {
        Path dir = Files.createTempDirectory("eger-server-override");
        System.setProperty("elium.dir", dir.toString());
        Path user = dir.resolve("launcher-user.properties");

        // Так выглядит файл после сохранения настроек старым лаунчером.
        Files.writeString(user, "serverHostOverride=\nserverPortOverride=25565\n");
        Config legacy = new Config();
        require("br18.joinserver.xyz".equals(legacy.effectiveServerHost()), "default host");
        require(legacy.effectiveServerPort() == 25568, "legacy port override ignored without host");

        Files.writeString(user, "serverHostOverride=example.org\nserverPortOverride=25570\n");
        Config custom = new Config();
        require("example.org".equals(custom.effectiveServerHost()), "custom host");
        require(custom.effectiveServerPort() == 25570, "custom port kept with host");

        Files.writeString(user, "serverHostOverride=example.org\nserverPortOverride=\n");
        Config defaultPort = new Config();
        require(defaultPort.effectiveServerPort() == 25568, "blank port uses default");

        System.out.println("OK ServerOverrideTest");
    }

    private static void require(boolean ok, String what) {
        if (!ok) throw new AssertionError("FAIL: " + what);
    }
}
