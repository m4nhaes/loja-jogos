plugins {
    alias(libs.plugins.android.application)
    // 1. Adicionamos o plugin do KSP (Substituto moderno do KAPT)
    id("com.google.devtools.ksp") version "2.2.20-2.0.2"
    alias(libs.plugins.kotlin.android)
}

android {
    namespace = "com.example.loja_de_jogos_digitais"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.example.loja_de_jogos_digitais"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"

        // Endereco da API. O padrao e o servidor local visto pelo emulador (10.0.2.2).
        // Para outro endereco, defina apiBaseUrl em gradle.properties ou na linha de comando:
        //   ./gradlew assembleDebug -PapiBaseUrl=https://api.exemplo.com/
        val apiBaseUrl = (project.findProperty("apiBaseUrl") as String?) ?: "http://10.0.2.2:8000/"
        buildConfigField("String", "API_BASE_URL", "\"$apiBaseUrl\"")
    }
    buildFeatures {
        buildConfig = true
    }
    kotlinOptions {
        jvmTarget = "11"
    }
}

dependencies {
    implementation(libs.androidx.appcompat)
    implementation(libs.material)
    implementation(libs.androidx.activity)
    implementation(libs.androidx.constraintlayout)
    implementation(libs.androidx.cardview)
    implementation(libs.core.ktx)
    testImplementation(libs.junit)
    androidTestImplementation(libs.androidx.junit)
    androidTestImplementation(libs.androidx.espresso.core)

    // Retrofit e Gson
    implementation("com.squareup.retrofit2:retrofit:2.9.0")
    implementation("com.squareup.retrofit2:converter-gson:2.9.0")

    // Glide
    implementation("com.github.bumptech.glide:glide:4.16.0")

    // Room
    val roomVersion = "2.6.1"
    implementation("androidx.room:room-runtime:$roomVersion")
    implementation("androidx.room:room-ktx:$roomVersion")

    // 2. Usamos 'ksp' em vez de 'kapt' para compilar o Room
    ksp("androidx.room:room-compiler:$roomVersion")
    // Mude de 1.19.0 para 1.15.0
    implementation("androidx.core:core-ktx:1.15.0")
}

configurations.all {
    resolutionStrategy {
        // Isso obriga o Gradle a usar a versão 1.15.0, ignorando a 1.19.0
        force("androidx.core:core:1.15.0")
        force("androidx.core:core-ktx:1.15.0")
    }
}