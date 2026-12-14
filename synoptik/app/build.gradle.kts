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
        versionCode = 1
        versionName = "0.1.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        debug {
            applicationIdSuffix = ".dev"
            versionNameSuffix = "-dev"
        }
        // Keep the manual USB bench independent of staging-only debug JNI libraries.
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

    // Experimental debug build only: use exact sources from the consolidated tree.
    sourceSets.named("debug") {
        kotlin.srcDirs("../engine/src", "../contracts/v0.1")
        kotlin.exclude("**/ContractTest.kt")
    }
    sourceSets.named("androidTest") {
        // Reuse the proven synthetic fixture, not the desktop runner or its loader.
        kotlin.srcDir("../engine/test")
        kotlin.exclude("**/CalibrationTest.kt", "**/ContinuityTest.kt", "**/Endurance.kt",
            "**/EngineTest.kt", "**/GenericScanTest.kt", "**/StressTest.kt")
    }
}

dependencies {
    implementation("com.herohan:UVCAndroid:1.0.13")
    // Staging only; pending ABI, 16 KiB, manifest and native license review.
    debugImplementation("org.opencv:opencv:4.9.0")
    implementation(platform("androidx.compose:compose-bom:2025.04.01"))
    implementation("androidx.activity:activity-compose:1.10.1")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.9.0")
    testImplementation("junit:junit:4.13.2")
    androidTestImplementation("androidx.test.ext:junit:1.2.1")
    androidTestImplementation("androidx.test:runner:1.6.2")
}
