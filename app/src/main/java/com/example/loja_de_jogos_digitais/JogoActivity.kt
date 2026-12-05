package com.example.loja_de_jogos_digitais

import android.app.AlertDialog
import android.content.Intent
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.util.Log
import android.view.View
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.bumptech.glide.Glide
import com.example.loja_de_jogos_digitais.adapter.AvaliacaoAdapter
import com.example.loja_de_jogos_digitais.api.RetrofitClient
import com.example.loja_de_jogos_digitais.database.AppDatabase
import com.example.loja_de_jogos_digitais.database.SessionManager
import com.example.loja_de_jogos_digitais.database.SyncManager
import com.example.loja_de_jogos_digitais.model.*
import retrofit2.Call
import retrofit2.Callback
import retrofit2.Response
import com.example.loja_de_jogos_digitais.adapter.JogoDetalheGeneroAdapter

/**
 * Activity que exibe os detalhes de um jogo específico.
 * Permite a visualização de informações, compra, presente e submissão de avaliações.
 */
class JogoActivity : BaseNavigationActivity() {

    private lateinit var avaliacaoAdapter: AvaliacaoAdapter
    private var jogoAtual: Jogo? = null
    private lateinit var db: AppDatabase

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_jogo)
        
        db = AppDatabase.getDatabase(this)
        
        configurarMenuInferior()
        configurarNavegaçãoPerfil()
        
        val jogoId = intent.getIntExtra("JOGO_ID", -1)

        if (jogoId != -1) {
            buscarDetalhesDoJogo(jogoId)
            verificarPermissaoDeAvaliacao(jogoId)
        } else {
            Toast.makeText(this, "Erro ao identificar o jogo", Toast.LENGTH_SHORT).show()
            finish()
        }

        configurarRecyclerViewAvaliacoes()
        configurarAcoesCompra()
        configurarBotaoAvaliar(jogoId)
    }

    /**
     * Configura os cliques para acessar a área da conta.
     */
    private fun configurarNavegaçãoPerfil() {
        val imgUsuarioHeader = findViewById<ImageView>(R.id.imgUsuarioHeader)
        val iconeUsuario = findViewById<ImageView>(R.id.icone_usuario)
        val intentParaConta = Intent(this, ContaActivity::class.java)

        imgUsuarioHeader.setOnClickListener { startActivity(intentParaConta) }
        iconeUsuario.setOnClickListener { startActivity(intentParaConta) }
    }

    private fun configurarRecyclerViewAvaliacoes() {
        val rvAvaliacoes = findViewById<RecyclerView>(R.id.recyclerAvaliacoes)
        rvAvaliacoes.layoutManager = LinearLayoutManager(this)
        avaliacaoAdapter = AvaliacaoAdapter(emptyList())
        rvAvaliacoes.adapter = avaliacaoAdapter
    }

    private fun configurarAcoesCompra() {
        findViewById<Button>(R.id.btn_comprar).setOnClickListener {
            jogoAtual?.let { abrirDialogCompra(it, isPresente = false) }
        }

        findViewById<Button>(R.id.btn_presentear).setOnClickListener {
            jogoAtual?.let { abrirDialogCompra(it, isPresente = true) }
        }
    }

    /**
     * Obtém os dados detalhados do jogo via API.
     */
    private fun buscarDetalhesDoJogo(id: Int) {
        RetrofitClient.instance.getJogoDetalhes(id).enqueue(object : Callback<Jogo> {
            override fun onResponse(call: Call<Jogo>, response: Response<Jogo>) {
                if (response.isSuccessful && response.body() != null) {
                    jogoAtual = response.body()!!
                    preencherTela(jogoAtual!!)
                }
            }
            override fun onFailure(call: Call<Jogo>, t: Throwable) {
                Log.e("API_JOGO", "Erro ao buscar detalhes do jogo", t)
            }
        })
    }

    /**
     * Preenche os componentes visuais com as informações do objeto Jogo.
     */
    private fun preencherTela(jogo: Jogo) {
        findViewById<TextView>(R.id.txtTituloHeader).text = jogo.titulo
        findViewById<TextView>(R.id.view_descricao).text = jogo.descricao
        findViewById<TextView>(R.id.view_lancamento).text = jogo.dataLancamento
        findViewById<TextView>(R.id.view_criadores).text = jogo.equipeDev
        findViewById<TextView>(R.id.view_publicadora).text = jogo.publicadora
        findViewById<TextView>(R.id.view_titulo_jogo).text = jogo.titulo

        val txtPreco = findViewById<TextView>(R.id.view_preco_jogo)
        txtPreco.text = if (jogo.preco == 0.0) "Grátis" else String.format("R$ %.2f", jogo.preco).replace(".", ",")

        findViewById<TextView>(R.id.view_nota_jogo).text = "${jogo.mediaNotas ?: 0.0}/5"

        Glide.with(this).load(jogo.imagemBanner).centerCrop().into(findViewById(R.id.view_imagem_jogo))

        // Configuração dos carrosséis internos (Gêneros e Avaliações)
        val rvGeneros = findViewById<RecyclerView>(R.id.recycler_generos)
        rvGeneros.layoutManager = LinearLayoutManager(this, LinearLayoutManager.HORIZONTAL, false)
        rvGeneros.adapter = JogoDetalheGeneroAdapter(jogo.generos ?: emptyList())
        
        avaliacaoAdapter.atualizarLista(jogo.avaliacoes ?: emptyList())
    }

    /**
     * Valida se o usuário pode escrever uma avaliação (deve possuir o jogo e não ter avaliado ainda).
     */
    private fun verificarPermissaoDeAvaliacao(jogoId: Int) {
        val editAvaliacao = findViewById<EditText>(R.id.edit_avaliacao)
        val editNota = findViewById<EditText>(R.id.edit_nota_jogo)
        val btnEnviarAvaliacao = findViewById<Button>(R.id.btn_enviar_avaliacao)

        lifecycleScope.launch {
            // Consulta o banco local fora da thread principal
            val (possuiOJogo, jaAvaliou) = withContext(Dispatchers.IO) {
                val dao = db.jogoDao()
                Pair(
                    dao.obterBiblioteca().any { it.jogoFk == jogoId },
                    dao.obterMinhasAvaliacoes().any { it.jogoFk == jogoId }
                )
            }
            aplicarPermissaoDeAvaliacao(possuiOJogo, jaAvaliou, editAvaliacao, editNota, btnEnviarAvaliacao)
        }
    }

    private fun aplicarPermissaoDeAvaliacao(
        possuiOJogo: Boolean,
        jaAvaliou: Boolean,
        editAvaliacao: EditText,
        editNota: EditText,
        btnEnviarAvaliacao: Button
    ) {
        when {
            !possuiOJogo -> {
                editAvaliacao.isEnabled = false
                editAvaliacao.setText("Disponível apenas para proprietários.")
                editNota.visibility = View.GONE
                btnEnviarAvaliacao.visibility = View.GONE
            }
            jaAvaliou -> {
                editAvaliacao.isEnabled = false
                editAvaliacao.setText("Você já avaliou este título.")
                editNota.visibility = View.GONE
                btnEnviarAvaliacao.visibility = View.GONE
            }
            else -> {
                editAvaliacao.isEnabled = true
                editAvaliacao.text.clear()
                editNota.visibility = View.VISIBLE
                btnEnviarAvaliacao.visibility = View.VISIBLE
            }
        }
    }

    /**
     * Gerencia a submissão da nota e do comentário para o servidor.
     */
    private fun configurarBotaoAvaliar(jogoId: Int) {
        val btnEnviar = findViewById<Button>(R.id.btn_enviar_avaliacao)
        val editAvaliacao = findViewById<EditText>(R.id.edit_avaliacao)
        val editNota = findViewById<EditText>(R.id.edit_nota_jogo)

        btnEnviar.setOnClickListener {
            val comentario = editAvaliacao.text.toString().trim()
            val notaString = editNota.text.toString().trim()
            val nota = notaString.toIntOrNull()

            if (comentario.isEmpty() || nota == null || nota !in 0..5) {
                Toast.makeText(this, "Informe uma nota inteira entre 0 e 5 e um comentário.", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }

            btnEnviar.isEnabled = false
            btnEnviar.text = "ENVIANDO..."

            val token = "Bearer ${SessionManager(this).obterToken()}"
            val request = AvaliacaoRequest(jogoId, nota, comentario)

            RetrofitClient.instance.enviarAvaliacao(token, request).enqueue(object : Callback<AvaliacaoResponse> {
                override fun onResponse(call: Call<AvaliacaoResponse>, response: Response<AvaliacaoResponse>) {
                    if (response.isSuccessful) {
                        Toast.makeText(this@JogoActivity, "Avaliação enviada!", Toast.LENGTH_SHORT).show()
                        SyncManager(this@JogoActivity).sincronizarAvaliacoes {
                            runOnUiThread {
                                verificarPermissaoDeAvaliacao(jogoId)
                                buscarDetalhesDoJogo(jogoId)
                            }
                        }
                    } else {
                        btnEnviar.isEnabled = true
                        btnEnviar.text = "ENVIAR"
                        Toast.makeText(this@JogoActivity, "Falha ao processar avaliação.", Toast.LENGTH_SHORT).show()
                    }
                }
                override fun onFailure(call: Call<AvaliacaoResponse>, t: Throwable) {
                    btnEnviar.isEnabled = true
                    btnEnviar.text = "ENVIAR"
                    Toast.makeText(this@JogoActivity, "Erro de rede.", Toast.LENGTH_SHORT).show()
                }
            })
        }
    }

    /**
     * Exibe o diálogo de compra ou presente, gerenciando métodos de pagamento e quantidades.
     */
    private fun abrirDialogCompra(jogo: Jogo, isPresente: Boolean) {
        val dialogView = layoutInflater.inflate(R.layout.dialog_comprar, null)
        val dialog = AlertDialog.Builder(this).setView(dialogView).setCancelable(false).create()
        dialog.window?.setBackgroundDrawableResource(android.R.color.transparent)

        val editNomeCompras = dialogView.findViewById<EditText>(R.id.edit_nome_compras)
        val editQuantidadeCompras = dialogView.findViewById<EditText>(R.id.edit_quantidade_compras)
        val tvTotalCompra = dialogView.findViewById<TextView>(R.id.tvTotalCompra)
        val btnConfirmarCompra = dialogView.findViewById<Button>(R.id.btnConfirmarCompra)
        
        var metodoPagamento = ""
        dialogView.findViewById<LinearLayout>(R.id.boxNomeJogador).visibility = if (isPresente) View.VISIBLE else View.GONE

        // Lógica para jogos gratuitos vs pagos no diálogo
        if (jogo.preco == 0.0) {
            dialogView.findViewById<Button>(R.id.btnPgGratis).visibility = View.VISIBLE
            metodoPagamento = "GRATIS"
            tvTotalCompra.text = "TOTAL: GRÁTIS"
            desabilitarMetodosPagamento(dialogView)
        } else {
            dialogView.findViewById<Button>(R.id.btnPgGratis).visibility = View.GONE
            tvTotalCompra.text = String.format("TOTAL: R$ %.2f", jogo.preco).replace(".", ",")
            configurarSelecaoPagamento(dialogView) { metodoPagamento = it }
        }

        // Atualização dinâmica do preço total baseada na quantidade
        editQuantidadeCompras.addTextChangedListener(object : TextWatcher {
            override fun afterTextChanged(s: Editable?) {
                if (jogo.preco > 0.0) {
                    val qtd = s?.toString()?.toIntOrNull() ?: 1
                    tvTotalCompra.text = String.format("TOTAL: R$ %.2f", jogo.preco * qtd).replace(".", ",")
                }
            }
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {}
        })

        dialogView.findViewById<Button>(R.id.btnCancelarCompra).setOnClickListener { dialog.dismiss() }

        btnConfirmarCompra.setOnClickListener {
            if (metodoPagamento.isEmpty()) {
                Toast.makeText(this, "Selecione o pagamento!", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }
            processarCompra(jogo.id, isPresente, metodoPagamento, editQuantidadeCompras.text.toString(), editNomeCompras.text.toString(), dialog)
        }
        dialog.show()
    }

    private fun desabilitarMetodosPagamento(view: View) {
        val botoes = listOf(R.id.btnPgPix, R.id.btnPgCredito, R.id.btnPgBoleto)
        botoes.forEach { id ->
            view.findViewById<Button>(id).apply { isEnabled = false; alpha = 0.3f }
        }
    }

    private fun configurarSelecaoPagamento(view: View, onSelect: (String) -> Unit) {
        val botoes = listOf(R.id.btnPgPix, R.id.btnPgCredito, R.id.btnPgBoleto)
        botoes.forEach { id ->
            view.findViewById<Button>(id).setOnClickListener {
                val texto = (it as Button).text.toString().uppercase()
                onSelect(texto)
                Toast.makeText(this, "Selecionado: $texto", Toast.LENGTH_SHORT).show()
            }
        }
    }

    /**
     * Envia a requisição de compra para a API e sincroniza os dados locais em seguida.
     */
    private fun processarCompra(jogoId: Int, isPresente: Boolean, metodo: String, qtdStr: String, amigoIdStr: String, dialog: AlertDialog) {
        val btnConfirmar = dialog.findViewById<Button>(R.id.btnConfirmarCompra)
        btnConfirmar?.isEnabled = false
        btnConfirmar?.text = "PROCESSANDO..."

        val token = "Bearer ${SessionManager(this).obterToken()}"
        val quantidade = qtdStr.toIntOrNull() ?: 1

        val callback = object : Callback<Any> {
            override fun onResponse(call: Call<Any>, response: Response<Any>) {
                if (response.isSuccessful) {
                    sincronizarEFechar(dialog)
                } else {
                    btnConfirmar?.isEnabled = true
                    btnConfirmar?.text = "COMPRAR"
                }
            }
            override fun onFailure(call: Call<Any>, t: Throwable) {
                btnConfirmar?.isEnabled = true
            }
        }

        if (isPresente) {
            // Alterado: Agora enviamos a String direto (amigoIdStr), sem converter para Int.
            // Isso permite que o backend decida se é um ID ou um Nome.
            RetrofitClient.instance.comprarPresente(token, CompraPresenteRequest(jogoId, amigoIdStr, metodo, quantidade)).enqueue(callback as Callback<CompraPresenteResponse>)
        } else {
            RetrofitClient.instance.comprarJogo(token, CompraRequest(jogoId, metodo, quantidade)).enqueue(callback as Callback<CompraResponse>)
        }
    }

    private fun sincronizarEFechar(dialog: AlertDialog) {
        val syncManager = SyncManager(this)
        syncManager.sincronizarCompras {
            syncManager.sincronizarBiblioteca {
                runOnUiThread {
                    if (!isFinishing && !isDestroyed) {
                        dialog.dismiss()
                        Toast.makeText(this, "Compra realizada com sucesso!", Toast.LENGTH_SHORT).show()
                        jogoAtual?.id?.let { verificarPermissaoDeAvaliacao(it) }
                    }
                }
            }
        }
    }
}
