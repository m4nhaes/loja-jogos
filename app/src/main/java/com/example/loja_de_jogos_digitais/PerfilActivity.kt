package com.example.loja_de_jogos_digitais

import android.app.AlertDialog
import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.TextView
import android.widget.Toast
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import com.example.loja_de_jogos_digitais.api.RetrofitClient
import com.example.loja_de_jogos_digitais.database.AppDatabase
import com.example.loja_de_jogos_digitais.database.LocalPerfil
import com.example.loja_de_jogos_digitais.database.SessionManager
import okhttp3.ResponseBody
import retrofit2.Call
import retrofit2.Callback
import retrofit2.Response

/**
 * Activity que exibe as informações detalhadas do perfil do usuário.
 * Permite visualizar dados como nome, e-mail, telefone, localização e CPF,
 * recuperados diretamente da base de dados local, além de permitir a exclusão da conta.
 */
class PerfilActivity : BaseNavigationActivity() {

    private lateinit var db: AppDatabase
    private lateinit var sessionManager: SessionManager

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_perfil)

        db = AppDatabase.getDatabase(this)
        sessionManager = SessionManager(this)

        carregarDadosPerfil()
        configurarBotoes()
        configurarMenuInferior()
    }

    /**
     * Recupera as informações do perfil do banco de dados Room e as exibe na interface.
     */
    private fun carregarDadosPerfil() {
        val usuarioId = sessionManager.obterUsuarioId()

        if (usuarioId != -1) {
            lifecycleScope.launch {
                // Consulta o banco local fora da thread principal
                val perfil = withContext(Dispatchers.IO) { db.jogoDao().obterPerfil(usuarioId) }
                exibirPerfil(perfil)
            }
        } else {
            Toast.makeText(this, "Sessão inválida. Por favor, faça login.", Toast.LENGTH_SHORT).show()
        }
    }

    /**
     * Exibe na interface o perfil lido do banco local.
     */
    private fun exibirPerfil(perfil: LocalPerfil?) {
        if (perfil != null) {
            findViewById<TextView>(R.id.view_nivel_usr).text = perfil.nivel.toString()
            findViewById<TextView>(R.id.view_nome_perfil).text = perfil.nome
            findViewById<TextView>(R.id.view_email_perfil).text = perfil.email
            findViewById<TextView>(R.id.view_telefone_perfil).text = perfil.telefone
            findViewById<TextView>(R.id.view_localizacao_perfil).text = perfil.localizacao
            findViewById<TextView>(R.id.view_cpf_perfil).text = perfil.cpf
        } else {
            Toast.makeText(this, "Perfil não encontrado localmente.", Toast.LENGTH_SHORT).show()
        }
    }

    /**
     * Configura as ações dos botões presentes na tela de perfil.
     */
    private fun configurarBotoes() {
        findViewById<Button>(R.id.btnApagarConta).setOnClickListener {
            exibirConfirmacaoExclusao()
        }
    }

    /**
     * Exibe um alerta de confirmação antes de proceder com a exclusão da conta.
     */
    private fun exibirConfirmacaoExclusao() {
        AlertDialog.Builder(this)
            .setTitle("Excluir Conta")
            .setMessage("Tem certeza que deseja apagar sua conta permanentemente? Esta ação não pode ser desfeita e você perderá todos os seus jogos e histórico.")
            .setPositiveButton("Sim, Excluir") { _, _ -> executarExclusaoNaApi() }
            .setNegativeButton("Cancelar", null)
            .show()
    }

    /**
     * Realiza a chamada para a API para remover a conta do servidor.
     */
    private fun executarExclusaoNaApi() {
        val token = "Bearer ${sessionManager.obterToken()}"

        RetrofitClient.instance.apagarConta(token).enqueue(object : Callback<ResponseBody> {
            override fun onResponse(call: Call<ResponseBody>, response: Response<ResponseBody>) {
                if (response.isSuccessful) {
                    Toast.makeText(this@PerfilActivity, "Conta excluída com sucesso.", Toast.LENGTH_LONG).show()
                    realizarLimpezaELogout()
                } else {
                    Toast.makeText(this@PerfilActivity, "Erro ao excluir conta no servidor.", Toast.LENGTH_SHORT).show()
                }
            }

            override fun onFailure(call: Call<ResponseBody>, t: Throwable) {
                Toast.makeText(this@PerfilActivity, "Falha na conexão com o servidor.", Toast.LENGTH_SHORT).show()
            }
        })
    }

    /**
     * Limpa todos os dados locais do aplicativo (banco e sessão) e redireciona para a tela de login.
     */
    private fun realizarLimpezaELogout() {
        Thread {
            // Limpeza completa de todas as tabelas locais
            db.jogoDao().limparBancoCompleto()
            sessionManager.encerrarSessao()

            runOnUiThread {
                val intent = Intent(this, MainLoginActivity::class.java)
                intent.flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
                startActivity(intent)
                finish()
            }
        }.start()
    }
}
