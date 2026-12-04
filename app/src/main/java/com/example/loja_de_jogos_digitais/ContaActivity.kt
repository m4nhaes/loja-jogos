package com.example.loja_de_jogos_digitais

import android.content.Intent
import android.os.Bundle
import android.widget.ImageView
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.constraintlayout.widget.ConstraintLayout
import com.example.loja_de_jogos_digitais.database.SessionManager
import com.example.loja_de_jogos_digitais.database.AppDatabase
import com.example.loja_de_jogos_digitais.database.SyncManager

/**
 * Activity responsável por exibir as informações da conta do usuário.
 * Centraliza o acesso ao perfil, biblioteca, histórico de compras e avaliações.
 */
class ContaActivity : BaseNavigationActivity() {

    private lateinit var sessionManager: SessionManager
    private lateinit var database: AppDatabase
    private lateinit var syncManager: SyncManager

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_conta)

        sessionManager = SessionManager(this)
        database = AppDatabase.getDatabase(this)
        syncManager = SyncManager(this)

        // Sincroniza os dados remotamente ao abrir a tela para garantir informações atualizadas
        syncManager.sincronizarTudo {
            runOnUiThread { carregarDadosDoBancoLocal() }
        }

        configurarComponentesInterface()
        configurarMenuInferior()
    }

    override fun onResume() {
        super.onResume()
        // Atualiza a interface sempre que o usuário retornar a esta tela
        carregarDadosDoBancoLocal()
    }

    /**
     * Recupera os dados do perfil do usuário do banco de dados local (Room)
     * e atualiza os elementos visuais da tela.
     */
    private fun carregarDadosDoBancoLocal() {
        val usuarioId = sessionManager.obterUsuarioId()

        Thread {
            val perfil = database.jogoDao().obterPerfil(usuarioId)

            runOnUiThread {
                if (perfil != null) {
                    // Mapeamento dos dados do perfil para os campos de texto
                    findViewById<TextView>(R.id.view_mome_usuario).text = perfil.nome
                    findViewById<TextView>(R.id.view_email_usuario).text = perfil.email
                    findViewById<TextView>(R.id.view_nivel_usr).text = perfil.nivel.toString()

                    findViewById<TextView>(R.id.view_num_jogos).text = perfil.totalJogos.toString()
                    findViewById<TextView>(R.id.view_num_avaliacoes).text = perfil.totalAvaliacoes.toString()
                    findViewById<TextView>(R.id.view_num_compras).text = perfil.totalCompras.toString()
                } else {
                    // Caso o perfil não esteja no banco, utiliza dados básicos da sessão
                    findViewById<TextView>(R.id.view_mome_usuario).text = sessionManager.obterUsuarioNome()
                    findViewById<TextView>(R.id.view_email_usuario).text = sessionManager.obterUsuarioEmail()
                }
            }
        }.start()
    }

    /**
     * Define as ações de clique para os botões de navegação e logout.
     */
    private fun configurarComponentesInterface() {
        findViewById<ConstraintLayout>(R.id.btn_biblioteca).setOnClickListener {
            startActivity(Intent(this, BibliotecaActivity::class.java))
        }

        findViewById<ConstraintLayout>(R.id.btn_compras).setOnClickListener {
            startActivity(Intent(this, HistoricoComprasActivity::class.java))
        }

        findViewById<ConstraintLayout>(R.id.btn_avaliacoes).setOnClickListener {
            startActivity(Intent(this, HistoricoAvaliacoesActivity::class.java))
        }

        findViewById<ConstraintLayout>(R.id.btn_usuario).setOnClickListener {
            startActivity(Intent(this, PerfilActivity::class.java))
        }

        findViewById<ConstraintLayout>(R.id.btn_sair).setOnClickListener {
            realizarLogout()
        }
    }

    /**
     * Limpa os dados sensíveis do usuário, encerra a sessão e retorna à tela de login.
     */
    private fun realizarLogout() {
        Thread {
            // Remove todos os dados locais do usuario (perfil, biblioteca, compras e avaliacoes)
            database.jogoDao().limparBancoCompleto()
            sessionManager.encerrarSessao()

            runOnUiThread {
                Toast.makeText(this, "Sessão encerrada com sucesso", Toast.LENGTH_SHORT).show()
                val intent = Intent(this, MainLoginActivity::class.java)
                intent.flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
                startActivity(intent)
                finish()
            }
        }.start()
    }
}
