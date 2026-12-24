plugins {
    id("net.fabricmc.fabric-loom") version "1.20.2"
}

version = "0.2.2"
base.archivesName = "better-minecraft-graphics"

dependencies {
    minecraft("com.mojang:minecraft:26.4.1")
    implementation("net.fabricmc:fabric-loader:0.20.1")
}

loom.accessWidenerPath = file("src/main/resources/bmg.accesswidener")

java.toolchain.languageVersion = JavaLanguageVersion.of(25)

tasks {
    withType<JavaCompile>().configureEach {
        options.release = 25
        options.encoding = "UTF-8"
    }
    processResources {
        val modVersion = project.version.toString()
        inputs.property("version", modVersion)
        val light = System.getenv("BMG_LIGHT") != null // without the big pictures, for testing with -Dbmg.pack
        inputs.property("light", light)
        // For everybody else: without the pictures that follow the ones of the game closely, so the game shows its own
        val open = System.getenv("BMG_PUBLIC") != null
        inputs.property("open", open)
        from("src/pack") {
            into("pack")
            if (light) exclude("**/textures/entity/**")
            if (open) file("tools/not-public.txt").readLines().filter { it.isNotBlank() }.forEach { exclude("**/minecraft/textures/$it.png*") }
        }
        filesMatching("fabric.mod.json") { expand("version" to modVersion) }
    }
}
