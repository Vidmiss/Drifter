# Drifter 2.2.1: Paper 1.21.5

A small plugin that installs the Drifter data pack (in `pack/`) into the main world's `datapacks` folder on start-up.
It checks the server version and refuses to install on anything outside 1.21.5.

**Build:** `./build.sh` → `Drifter-paper-1.21.5-2.2.1.jar` (needs a JDK 21+). Put it in your server's `plugins` folder.

`stubs/` holds compile-only copies of the five Bukkit methods the plugin calls, so it builds without downloading the Paper API.

Generated from the `main` branch (`gen_pack.py` + `release.py`); edit there, not here.
