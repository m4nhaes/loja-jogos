package com.example.loja_de_jogos_digitais.database

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

/**
 * Ponto de acesso principal para a persistência de dados local do aplicativo.
 * Define as entidades que compõem o banco de dados e as versões do schema.
 */
@Database(
    entities = [LocalBiblioteca::class, LocalCompra::class, LocalAvaliacao::class, LocalPerfil::class],
    version = 1,
    exportSchema = false
)
abstract class AppDatabase : RoomDatabase() {

    /** Proporciona acesso ao DAO que contém os métodos de manipulação de dados. */
    abstract fun jogoDao(): JogoDao

    companion object {
        @Volatile
        private var INSTANCE: AppDatabase? = null

        /**
         * Retorna a instância única do banco de dados (Singleton).
         * @param context Contexto da aplicação para inicialização do Room.
         */
        fun getDatabase(context: Context): AppDatabase {
            return INSTANCE ?: synchronized(this) {
                val instance = Room.databaseBuilder(
                    context.applicationContext,
                    AppDatabase::class.java,
                    "loja_jogos_database"
                )
                .build()
                INSTANCE = instance
                instance
            }
        }
    }
}
