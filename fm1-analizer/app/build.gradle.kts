plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}
val compilation = providers.gradleProperty("fm1Build").orElse("1").map(String::toInt)

android {
    namespace = "com.josxtm.fm1analizer"
    compileSdk = 35
    defaultConfig {
        applicationId = "com.josxtm.fm1analizer"
        minSdk = 29
        targetSdk = 35
        versionCode = compilation.get()
        versionName = "1.0"
    }
    sourceSets.getByName("main") {
        java.srcDir("../../shared/compatibility/android/src/main/java")
        assets.srcDir("../../shared/compatibility/android/src/main/assets")
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
kotlin { jvmToolchain(17) }
dependencies {
    implementation(project(":core"))
    implementation(platform("androidx.compose:compose-bom:2025.06.01"))
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.activity:activity-compose:1.10.1")
    implementation("androidx.core:core-ktx:1.16.0")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3")
}
