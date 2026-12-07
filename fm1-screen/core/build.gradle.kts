plugins {
    id("org.jetbrains.kotlin.jvm")
}

kotlin {
    jvmToolchain(17)
}

dependencies {
    testImplementation("org.json:json:20250107")
    testImplementation("junit:junit:4.13.2")
}
