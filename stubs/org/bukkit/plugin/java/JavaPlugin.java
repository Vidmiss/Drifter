package org.bukkit.plugin.java;
// Compile-only stub: mirrors the exact signatures of the real Bukkit/Paper methods Drifter calls.
public abstract class JavaPlugin {
    public void onLoad() {}
    public void onEnable() {}
    public void onDisable() {}
    public java.util.logging.Logger getLogger() { throw new UnsupportedOperationException(); }
    public final org.bukkit.Server getServer() { throw new UnsupportedOperationException(); }
    public java.io.InputStream getResource(String filename) { throw new UnsupportedOperationException(); }
}
