import java.io.File

plugins {
    id("net.fabricmc.fabric-loom") version "1.20.2"
}

version = "0.2.7"
base.archivesName = "better-minecraft-graphics"

dependencies {
    minecraft("com.mojang:minecraft:26.4.1")
    implementation("net.fabricmc:fabric-loader:0.20.1")

    testImplementation(platform("org.junit:junit-bom:5.13.4"))
    testImplementation("org.junit.jupiter:junit-jupiter")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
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

tasks.test {
    useJUnitPlatform()
    maxHeapSize = "2g"
    testLogging.showStandardStreams = true
}

// Builds joints of blocks in the real game, with a hidden window, and takes pictures of them, see PlayTest.java
val playtest by sourceSets.creating {
    compileClasspath += sourceSets.main.get().compileClasspath + sourceSets.main.get().output
    runtimeClasspath += sourceSets.main.get().runtimeClasspath + sourceSets.main.get().output
}
val playTestFolder = layout.buildDirectory.dir("playtest").get().asFile
loom.runs.create("playTest") {
    client()
    source(playtest)
    runDirectory = playTestFolder
}
val preparePlayTest by tasks.registering {
    val folder = playTestFolder
    val pack = System.getenv("PLAYTEST_PACK") // a resource pack that the pictures should show
    doLast {
        folder.deleteRecursively()
        folder.mkdirs()
        if (pack != null) File(pack).copyTo(folder.resolve("resourcepacks/pack.zip"))
        folder.resolve("options.txt").writeText(
            "onboardAccessibility:false\npauseOnLostFocus:false\ntutorialStep:none\nskipMultiplayerWarning:true\n" +
                "renderDistance:6\nsimulationDistance:5\nsoundCategory_master:0.0\nfullscreen:false\noverrideWidth:1280\noverrideHeight:720\n" +
                "resourcePacks:[\"vanilla\"" + (if (pack != null) ",\"file/pack.zip\"" else "") + "]\n")
    }
}
tasks.matching { it.name == "runPlayTest" }.configureEach {
    dependsOn(preparePlayTest)
    (this as JavaExec).isIgnoreExitValue = true
    val result = playTestFolder.resolve("result.txt")
    doLast {
        val text = if (result.exists()) result.readText() else "the game stopped early"
        if (text != "OK") throw GradleException("Play test: $text")
    }
}
tasks.register("playTest") {
    group = "verification"
    description = "Takes pictures of joints of blocks in the real game"
    dependsOn("runPlayTest")
}
