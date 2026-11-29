plugins { id("com.android.application") }
android {
    namespace = "io.github.kartikeya27.commerce"
    compileSdk = 35
    defaultConfig {
        applicationId = "io.github.kartikeya27.commerce"
        minSdk = 23
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
