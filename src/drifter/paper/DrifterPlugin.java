package drifter.paper;

import org.bukkit.plugin.java.JavaPlugin;

import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.io.Reader;
import java.nio.file.AtomicMoveNotSupportedException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.Arrays;
import java.util.Properties;

/**
 * Drifter for Paper (1.21 to 26.4).
 *
 * Paper runs vanilla data packs, so the plugin's job is to keep the multi-version Drifter data pack
 * installed in the main world. It copies the pack in onLoad, before the worlds load, so it is active
 * on the same start-up. The pack itself picks the right overlay for the server's Minecraft version.
 */
public final class DrifterPlugin extends JavaPlugin {
    private static final String PACK = "Drifter.zip";
    private Path installedTo;

    private boolean wrongVersion;

    @Override
    public void onLoad() {
        wrongVersion = !versionFits();
        if (wrongVersion) return;
        Path world = getServer().getWorldContainer().toPath().resolve(levelName());
        installedTo = install(world);
    }

    /** Each Drifter Paper jar is built for one range of Minecraft versions (drifter-range.txt: min maxExclusive). */
    private boolean versionFits() {
        String[] range;
        try (InputStream in = getResource("drifter-range.txt")) {
            if (in == null) return true;
            range = new String(in.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8).trim().split("\\s+");
        } catch (IOException e) {
            return true;
        }
        // "1.21.4-R0.1-SNAPSHOT" on 1.21.x, "26.3.build.277-stable" on 26.x: keep only the leading numbers
        String server = getServer().getBukkitVersion();
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("^\\d+(\\.\\d+){0,2}").matcher(server);
        String mc = m.find() ? m.group() : server;
        int[] v = parse(mc);
        if (v == null || range.length < 3) {
            getLogger().warning("Couldn't read the server version (" + server + "); installing anyway.");
            return true;
        }
        if (compare(v, parse(range[0])) >= 0 && compare(v, parse(range[1])) < 0) return true;
        getLogger().severe("This Drifter jar is for Minecraft " + range[2] + ", but the server runs " + mc
                + ". Nothing was installed. Use the Drifter Paper jar made for " + mc + ".");
        return false;
    }

    private static int[] parse(String s) {
        String[] parts = s.split("\\.");
        int[] out = new int[3];
        try {
            for (int i = 0; i < parts.length && i < 3; i++) out[i] = Integer.parseInt(parts[i]);
        } catch (NumberFormatException e) {
            return null;
        }
        return out;
    }

    private static int compare(int[] a, int[] b) {
        for (int i = 0; i < 3; i++) if (a[i] != b[i]) return Integer.compare(a[i], b[i]);
        return 0;
    }

    @Override
    public void onEnable() {
        if (wrongVersion) {
            getLogger().severe("Drifter is not active: wrong jar for this Minecraft version (see the message above).");
            return;
        }
        // Double-check against the folder the server really used for its main world
        if (!getServer().getWorlds().isEmpty()) {
            File main = getServer().getWorlds().get(0).getWorldFolder();
            Path expected = main.toPath().resolve("datapacks").resolve(PACK);
            if (installedTo == null || !expected.toAbsolutePath().normalize().equals(installedTo.toAbsolutePath().normalize())) {
                if (install(main.toPath()) != null) {
                    getLogger().warning("The main world is in " + main + ". Drifter was installed there; restart the server once to activate it.");
                }
            }
        }
        getLogger().info("Drifter is active. Operators can open the settings with /function drifter:settings");
    }

    private Path install(Path worldDir) {
        Path target = worldDir.resolve("datapacks").resolve(PACK);
        try {
            byte[] bundled;
            try (InputStream in = getResource(PACK)) {
                if (in == null) {
                    getLogger().severe(PACK + " is missing from the plugin jar");
                    return null;
                }
                bundled = in.readAllBytes();
            }
            if (Files.exists(target) && Arrays.equals(Files.readAllBytes(target), bundled)) {
                return target;
            }
            boolean update = Files.exists(target);
            Files.createDirectories(target.getParent());
            Path tmp = target.resolveSibling(PACK + ".tmp");
            Files.write(tmp, bundled);
            try {
                Files.move(tmp, target, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
            } catch (AtomicMoveNotSupportedException e) {
                Files.move(tmp, target, StandardCopyOption.REPLACE_EXISTING);
            }
            getLogger().info((update ? "Updated" : "Installed") + " the Drifter data pack: " + target);
            return target;
        } catch (IOException e) {
            getLogger().severe("Could not install the Drifter data pack into " + target + ": " + e);
            return null;
        }
    }

    private static String levelName() {
        Properties props = new Properties();
        try (Reader r = Files.newBufferedReader(Paths.get("server.properties"))) {
            props.load(r);
        } catch (IOException ignored) {
            // first start: server.properties doesn't exist yet, so the default name applies
        }
        String name = props.getProperty("level-name", "world").trim();
        return name.isEmpty() ? "world" : name;
    }
}
