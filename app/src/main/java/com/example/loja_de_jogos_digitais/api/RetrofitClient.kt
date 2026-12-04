package com.example.loja_de_jogos_digitais.api

import com.example.loja_de_jogos_digitais.BuildConfig
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

/**
 * Singleton que gerencia a instância do Retrofit para o projeto.
 * Centraliza a configuração da URL base e dos conversores de dados.
 */
object RetrofitClient {
    
    // URL base da API, definida em app/build.gradle.kts (propriedade apiBaseUrl).
    private val BASE_URL: String = BuildConfig.API_BASE_URL

    /**
     * Instância lazy do serviço ApiService.
     * Garante que o Retrofit seja inicializado apenas quando for necessário.
     */
    val instance: ApiService by lazy {
        val retrofit = Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()

        retrofit.create(ApiService::class.java)
    }
}
