package com.example.loja_de_jogos_digitais.model

import com.google.gson.annotations.SerializedName
import com.example.loja_de_jogos_digitais.database.LocalBiblioteca

/**
 * Modelos de dados utilizados para comunicação com a API e transferência de informações entre camadas.
 */

// --- Autenticação ---

data class LoginRequest(val email: String, val senha: String)

data class LoginResponse(
    @SerializedName("token_acesso") val tokenAcesso: String,
    @SerializedName("tipo_token") val tipoToken: String,
    val usuario: UsuarioDto
)

data class UsuarioResponse(
    @SerializedName("id") val idUsuario: Int,
    @SerializedName("nome") val nomeUsuario: String
)

data class CadastroRequest(
    val nome: String, val senha: String, val email: String,
    val telefone: String, val localizacao: String, val cpf: String
)

data class CadastroResponse(
    val mensagem: String,
    @SerializedName("id_jogador") val idJogador: Int
)

// --- Catálogo e Jogos ---

data class RespostaBuscaJogos(val total: Int, val jogos: List<Jogo>)

data class Jogo(
    val id: Int,
    val titulo: String,
    val descricao: String?,
    val preco: Double,
    @SerializedName("data_lancamento") val dataLancamento: String?,
    @SerializedName("classificacao_indicativa") val classificacaoIndicativa: String?,
    val publicadora: String?,
    @SerializedName("equipe_dev") val equipeDev: String?,
    @SerializedName("imagem_banner") val imagemBanner: String?,
    @SerializedName("imagem_thumb") val imagemThumb: String?,
    val generos: List<Genero>?,
    @SerializedName("media_notas") val mediaNotas: Double?,
    @SerializedName("total_avaliacoes") val totalAvaliacoes: Int?,
    val avaliacoes: List<Avaliacao>?
)

data class Genero(val id: Int, val genero: String)

data class Avaliacao(
    val id: Int,
    @SerializedName("jogador_nome") val jogadorNome: String,
    val nota: Double,
    val comentario: String,
    @SerializedName("data_avaliacao") val dataAvaliacao: String
)

// --- Perfil e Usuário ---

data class UsuarioDto(
    val id: Int, val nome: String, val email: String,
    val telefone: String, val localizacao: String, val cpf: String
)

data class MeusDadosResponse(
    val id: Int, val nome: String, val email: String, val telefone: String,
    val localizacao: String, val cpf: String, val xp: Int, val nivel: Int,
    @SerializedName("total_jogos") val totalJogos: Int,
    @SerializedName("total_avaliacoes") val totalAvaliacoes: Int,
    @SerializedName("total_compras") val totalCompras: Int,
    val apelidos: List<ApelidoDto>
)

data class ApelidoDto(val id: Int, val apelido: String)

// --- Biblioteca e Sincronização ---

data class SincronizarBibliotecaResponse(val total: Int, val biblioteca: List<ItemBibliotecaDto>)

data class ItemBibliotecaDto(
    @SerializedName("id_biblioteca") val idBiblioteca: Int,
    @SerializedName("jogo_fk") val jogoFk: Int,
    val titulo: String,
    val preco: Double,
    @SerializedName("classificacao_indicativa") val classificacaoIndicativa: String,
    @SerializedName("data_aquisicao") val dataAquisicao: String,
    @SerializedName("ultima_sessao") val ultimaSessao: String?,
    @SerializedName("capa_url") val capaUrl: String?
)

data class JogoBibliotecaUI(
    val titulo: String, var capaUrl: String, var ultimaSessao: String,
    var numeroCopias: Int, val copiasVinculadas: List<LocalBiblioteca>
)

// --- Compras ---

data class CompraRequest(val jogo_fk: Int, val pagamento: String, val quantia: Int)
// id_jogador_amigo alterado para String para aceitar tanto Nome quanto ID
data class CompraPresenteRequest(val jogo_fk: Int, val id_jogador_amigo: String, val pagamento: String, val quantia: Int)
data class CompraResponse(val mensagem: String, val id_compra: Int, val valor_pago: Double, val forma_pagamento: String)
data class CompraPresenteResponse(val mensagem: String)

data class SincronizarComprasResponse(val total: Int, val compras: List<CompraDto>)

data class CompraDto(
    @SerializedName("id_compra") val idCompra: Int,
    @SerializedName("jogo_fk") val jogoFk: Int,
    val titulo: String,
    @SerializedName("data_compra") val dataCompra: String,
    @SerializedName("valor_total") val valorTotal: Double,
    val quantia: Int,
    val pagamento: String,
    @SerializedName("status_devolucao") val statusDevolucao: String?,
    @SerializedName("data_solicitacao_devolucao") val dataSolicitacaoDevolucao: String?
)

// --- Avaliações (Envio) ---

data class SincronizarAvaliacoesResponse(val total: Int, val avaliacoes: List<AvaliacaoDto>)

data class AvaliacaoDto(
    @SerializedName("id_avaliacao") val idAvaliacao: Int,
    @SerializedName("jogo_fk") val jogoFk: Int,
    val titulo: String,
    val nota: Int,
    val comentario: String,
    @SerializedName("data_avaliacao") val dataAvaliacao: String
)

data class AvaliacaoRequest(val jogo_fk: Int, val nota: Int, val comentario: String)
data class AvaliacaoResponse(val mensagem: String)

// Modelo para testes ou uso local simples
data class JogoCopiaLocal(val id: Int, val titulo: String, val capaResId: Int, var ultimaSessao: String)
