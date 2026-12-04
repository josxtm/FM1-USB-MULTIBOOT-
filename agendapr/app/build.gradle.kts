plugins { id("com.android.application") }
android {
    namespace = "com.josxtm.agendapr"
    compileSdk = 35
    defaultConfig {
        applicationId = "com.josxtm.agendapr"
        minSdk = 26
        targetSdk = 35
        versionCode = 3
        versionName = "0.1.2-alpha"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
dependencies { testImplementation("junit:junit:4.13.2") }
