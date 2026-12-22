plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "io.github.josxtm.synoptik"
    compileSdk = 35

    defaultConfig {
        applicationId = "io.github.josxtm.synoptik"
        minSdk = 28
        targetSdk = 35
        versionCode = 2
        versionName = "0.1.0-RC1"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        if (providers.gradleProperty("synoptikQa").isPresent) {
            testInstrumentationRunnerArguments["class"] = if (providers.gradleProperty("studioDelta").isPresent) {
                "io.github.josxtm.synoptik.StudioIntegrationTest"
            } else listOf(
                "io.github.josxtm.synoptik.StudioIntegrationTest",
                "io.github.josxtm.synoptik.PublicationTest",
                "io.github.josxtm.synoptik.LiveLockTest",
                "io.github.josxtm.synoptik.NativeAlignmentTest",
                "io.github.josxtm.synoptik.UsbInboxTest",
                "synoptik.engine.StudioBridgeTest",
                "synoptik.engine.AndroidOpticalSmokeTest#nativeDetectionTrackingAndFreshnessForTwoSyntheticPanels",
            ).joinToString(",")
        }
    }

    if (providers.gradleProperty("synoptikQa").isPresent) testBuildType = "qa"
    buildTypes {
        // Release stays unsigned. Only the distinct QA package uses a test key.
        create("qa") {
            initWith(getByName("release"))
            matchingFallbacks += "release"
            applicationIdSuffix = ".qa"
            versionNameSuffix = "-qa"
            signingConfig = signingConfigs.getByName("debug")
        }
        debug {
            applicationIdSuffix = ".dev"
            versionNameSuffix = "-dev"
        }
        create("manual") {
            initWith(getByName("debug"))
            matchingFallbacks += "debug"
            applicationIdSuffix = ".manual"
            versionNameSuffix = "-manual"
        }
    }

    buildFeatures {
        compose = true
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

kotlin {
    compilerOptions.jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)

    sourceSets.named("main") {
        kotlin.srcDir("../contracts/v0.1")
        kotlin.exclude("**/ContractTest.kt")
    }
    for (variant in listOf("debug", "qa", "release")) {
        sourceSets.named(variant) { kotlin.srcDirs("../engine/src", "src/optical/java") }
    }
    sourceSets.named("manual") { kotlin.srcDir("src/manualOnly/java") }
    sourceSets.named("androidTest") {
        // Reuse the proven synthetic fixture, not the desktop runner or its loader.
        kotlin.srcDir("../engine/test")
        kotlin.exclude("**/CalibrationTest.kt", "**/ContinuityTest.kt", "**/Endurance.kt",
            "**/EngineTest.kt", "**/GenericScanTest.kt", "**/StressTest.kt")
    }
}

dependencies {
    implementation("com.herohan:UVCAndroid:1.0.13")
    for (variant in listOf("debug", "qa", "release")) {
        add("${variant}Implementation", "org.opencv:opencv:4.12.0")
    }
    implementation(platform("androidx.compose:compose-bom:2025.04.01"))
    implementation("androidx.activity:activity-compose:1.10.1")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.9.0")
    testImplementation("junit:junit:4.13.2")
    androidTestImplementation(platform("androidx.compose:compose-bom:2025.04.01"))
    androidTestImplementation("androidx.compose.ui:ui-test-junit4")
    androidTestImplementation("androidx.test.ext:junit:1.2.1")
    androidTestImplementation("androidx.test:runner:1.6.2")
}
