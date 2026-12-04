package com.example.loja_de_jogos_digitais.database

import android.content.Context
import com.example.loja_de_jogos_digitais.api.RetrofitClient
import com.example.loja_de_jogos_digitais.model.*
import retrofit2.Call
import retrofit2.Callback
import retrofit2.Response

/**
 * Responsável por coordenar a sincronização de dados entre a API remota e o banco de dados local.
 * Garante que as informações de perfil, biblioteca, compras e avaliações estejam atualizadas offline.
 */
class SyncManager(private val context: Context) {

    private val db = AppDatabase.getDatabase(context)
    private val sessionManager = SessionManager(context)

    /**
     * Retorna o token de autenticação formatado para o header das requisições.
     */
    private val tokenHeader: String
        get() = "Bearer ${sessionManager.obterToken() ?: ""}"

    /**
     * Executa o fluxo completo de sincronização de todos os módulos do usuário.
     */
    fun sincronizarTudo(onCompletado: (Boolean) -> Unit = {}) {
        if (!sessionManager.estaLogado()) {
            onCompletado(false)
            return
        }
        sincronizarPerfil {
            sincronizarBiblioteca {
                sincronizarCompras {
                    sincronizarAvaliacoes {
                        onCompletado(true)
                    }
                }
            }
        }
    }

    /**
     * Atualiza as informações de perfil e estatísticas do usuário no banco local.
     */
    fun sincronizarPerfil(onPronto: () -> Unit) {
        RetrofitClient.instance.getMeusDados(tokenHeader).enqueue(object : Callback<MeusDadosResponse> {
            override fun onResponse(call: Call<MeusDadosResponse>, response: Response<MeusDadosResponse>) {
                if (response.isSuccessful && response.body() != null) {
                    val dados = response.body()!!
                    val perfilLocal = LocalPerfil(
                        id = dados.id, nome = dados.nome, email = dados.email,
                        telefone = dados.telefone, localizacao = dados.localizacao, cpf = dados.cpf,
                        xp = dados.xp, nivel = dados.nivel, totalJogos = dados.totalJogos,
                        totalAvaliacoes = dados.totalAvaliacoes, totalCompras = dados.totalCompras
                    )
                    Thread {
                        db.jogoDao().salvarPerfil(perfilLocal)
                        onPronto()
                    }.start()
                } else onPronto()
            }
            override fun onFailure(call: Call<MeusDadosResponse>, t: Throwable) { onPronto() }
        })
    }

    /**
     * Sincroniza a biblioteca de jogos. Realiza chamadas adicionais para obter as URLs das capas,
     * garantindo que a visualização offline contenha as imagens.
     */
    fun sincronizarBiblioteca(onPronto: () -> Unit) {
        RetrofitClient.instance.getBibliotecaSinc(tokenHeader).enqueue(object : Callback<SincronizarBibliotecaResponse> {
            override fun onResponse(call: Call<SincronizarBibliotecaResponse>, response: Response<SincronizarBibliotecaResponse>) {
                if (response.isSuccessful && response.body() != null) {
                    val itensBibliotecaApi = response.body()!!.biblioteca

                    Thread {
                        val dao = db.jogoDao()

                        // Reaproveita o que ja esta no banco local: a ultima sessao de cada item
                        // e as capas ja conhecidas, indexadas por jogo.
                        val itensLocais = dao.obterBiblioteca().associateBy { it.idBiblioteca }
                        val capasPorJogo = itensLocais.values
                            .filter { it.capaUrl.isNotEmpty() }
                            .associate { it.jogoFk to it.capaUrl }
                            .toMutableMap()

                        val listaLocal = itensBibliotecaApi.map { item ->
                            // Busca a capa no servidor apenas para jogos ainda sem capa local,
                            // uma unica vez por jogo, mesmo que haja varias copias dele.
                            val urlCapa = capasPorJogo.getOrPut(item.jogoFk) { buscarCapa(item.jogoFk) }

                            LocalBiblioteca(
                                idBiblioteca = item.idBiblioteca,
                                jogoFk = item.jogoFk,
                                titulo = item.titulo,
                                preco = item.preco,
                                classificacaoIndicativa = item.classificacaoIndicativa,
                                dataAquisicao = item.dataAquisicao,
                                ultimaSessao = itensLocais[item.idBiblioteca]?.ultimaSessao ?: "Sem Registros",
                                capaUrl = urlCapa
                            )
                        }

                        dao.substituirBiblioteca(listaLocal)
                        onPronto()
                    }.start()
                } else onPronto()
            }
            override fun onFailure(call: Call<SincronizarBibliotecaResponse>, t: Throwable) { onPronto() }
        })
    }

    /**
     * Busca no servidor a URL da capa de um jogo. Executa de forma sincrona; deve ser chamada
     * fora da thread principal. Retorna uma string vazia se a capa nao puder ser obtida.
     */
    private fun buscarCapa(jogoId: Int): String {
        return try {
            val resposta = RetrofitClient.instance.getJogoDetalhes(jogoId).execute()
            if (resposta.isSuccessful) resposta.body()?.imagemThumb ?: "" else ""
        } catch (e: Exception) {
            e.printStackTrace()
            ""
        }
    }

    /**
     * Atualiza o histórico local de compras do usuário.
     */
    fun sincronizarCompras(onPronto: () -> Unit) {
        RetrofitClient.instance.getComprasSinc(tokenHeader).enqueue(object : Callback<SincronizarComprasResponse> {
            override fun onResponse(call: Call<SincronizarComprasResponse>, response: Response<SincronizarComprasResponse>) {
                if (response.isSuccessful && response.body() != null) {
                    val listaLocal = response.body()!!.compras.map {
                        LocalCompra(it.idCompra, it.jogoFk, it.titulo, it.dataCompra, it.valorTotal, it.quantia, it.pagamento, it.statusDevolucao, it.dataSolicitacaoDevolucao)
                    }
                    Thread {
                        db.jogoDao().salvarHistoricoCompras(listaLocal)
                        onPronto()
                    }.start()
                } else onPronto()
            }
            override fun onFailure(call: Call<SincronizarComprasResponse>, t: Throwable) { onPronto() }
        })
    }

    /**
     * Atualiza as avaliações feitas pelo usuário que estão registradas no servidor.
     */
    fun sincronizarAvaliacoes(onPronto: () -> Unit) {
        RetrofitClient.instance.getAvaliacoesSinc(tokenHeader).enqueue(object : Callback<SincronizarAvaliacoesResponse> {
            override fun onResponse(call: Call<SincronizarAvaliacoesResponse>, response: Response<SincronizarAvaliacoesResponse>) {
                if (response.isSuccessful && response.body() != null) {
                    val listaLocal = response.body()!!.avaliacoes.map {
                        LocalAvaliacao(it.idAvaliacao, it.jogoFk, it.titulo, it.nota, it.comentario, it.dataAvaliacao)
                    }
                    Thread {
                        db.jogoDao().salvarMinhasAvaliacoes(listaLocal)
                        onPronto()
                    }.start()
                } else onPronto()
            }
            override fun onFailure(call: Call<SincronizarAvaliacoesResponse>, t: Throwable) { onPronto() }
        })
    }
}
