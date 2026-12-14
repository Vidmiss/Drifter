package org.bukkit;
public interface Server {
    java.io.File getWorldContainer();
    java.util.List<World> getWorlds();
    String getBukkitVersion();
}
