package com.example.loja_de_jogos_digitais.database

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Transaction

/**
 * Interface de Acesso a Dados (DAO) para o banco de dados local Room.
 * Define as operações de consulta e persistência para as entidades do sistema.
 */
@Dao
interface JogoDao {

    // --- Operações da Biblioteca ---

    /** Recupera todos os títulos salvos na biblioteca local. */
    @Query("SELECT * FROM biblioteca")
    fun obterBiblioteca(): List<LocalBiblioteca>

    /** Salva ou atualiza uma lista de itens na biblioteca. */
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    fun salvarBiblioteca(itens: List<LocalBiblioteca>)

    /** Atualiza a data/hora da última sessão de jogo iniciada. */
    @Query("UPDATE biblioteca SET ultimaSessao = :sessao WHERE idBiblioteca = :id")
    fun atualizarSessao(id: Int, sessao: String)

    /**
     * Substitui a biblioteca local pela recebida do servidor, em uma unica transacao.
     * Itens que deixaram de existir no servidor (por exemplo, jogos devolvidos) sao removidos.
     */
    @Transaction
    fun substituirBiblioteca(itens: List<LocalBiblioteca>) {
        limparBiblioteca()
        salvarBiblioteca(itens)
    }

    // --- Operações de Histórico de Compras ---

    /** Recupera o histórico de compras ordenado pela data mais recente. */
    @Query("SELECT * FROM historico_compras ORDER BY dataCompra DESC")
    fun obterHistoricoCompras(): List<LocalCompra>

    /** Salva ou atualiza registros de transações de compra. */
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    fun salvarHistoricoCompras(compras: List<LocalCompra>)

    // --- Operações de Avaliações ---

    /** Recupera as avaliações registradas localmente. */
    @Query("SELECT * FROM minhas_avaliacoes")
    fun obterMinhasAvaliacoes(): List<LocalAvaliacao>

    /** Salva ou atualiza as avaliações do usuário. */
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    fun salvarMinhasAvaliacoes(avaliacoes: List<LocalAvaliacao>)

    // --- Operações de Perfil ---

    /** Recupera as informações de perfil de um usuário específico. */
    @Query("SELECT * FROM perfil_usuario WHERE id = :usuarioId LIMIT 1")
    fun obterPerfil(usuarioId: Int): LocalPerfil?

    /** Salva ou atualiza os dados do perfil do usuário. */
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    fun salvarPerfil(perfil: LocalPerfil)

    // --- Gerenciamento de Dados ---

    /** Remove todos os registros da biblioteca local. */
    @Query("DELETE FROM biblioteca")
    fun limparBiblioteca()

    /** Remove todos os registros de compras. */
    @Query("DELETE FROM historico_compras")
    fun limparCompras()

    /** Remove todos os registros de avaliações. */
    @Query("DELETE FROM minhas_avaliacoes")
    fun limparAvaliacoes()

    /** Remove os dados de perfil. */
    @Query("DELETE FROM perfil_usuario")
    fun limparPerfil()

    /**
     * Realiza a limpeza completa de todas as tabelas do banco de dados local.
     * Utilizado durante o logout ou exclusão de conta para garantir a privacidade dos dados.
     */
    @Transaction
    fun limparBancoCompleto() {
        limparBiblioteca()
        limparCompras()
        limparAvaliacoes()
        limparPerfil()
    }
}
