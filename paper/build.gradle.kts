// Optional: build the Paper plugin against the real API instead of the stubs used in release.py
plugins { java }
repositories { maven("https://repo.papermc.io/repository/maven-public/") }
dependencies { compileOnly("io.papermc.paper:paper-api:1.21-R0.1-SNAPSHOT") }
java { toolchain.languageVersion.set(JavaLanguageVersion.of(21)) }
sourceSets["main"].java.setSrcDirs(listOf("src"))
tasks.jar {
    from("plugin.yml")
    from("../dist/Drifter-datapack-1.21-26.4.zip") { rename { "Drifter.zip" } }
}
