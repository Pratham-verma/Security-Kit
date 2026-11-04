plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.example.shop"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.example.shop"
        minSdk = 21
        targetSdk = 35
        versionCode = 12
        versionName = "1.4.0"
        buildConfigField("String", "API_BASE", "\"http://api.shop.example\"")
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            isDebuggable = true
        }
    }
    buildFeatures { buildConfig = true }
}

dependencies {
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("androidx.biometric:biometric:1.1.0")
}
