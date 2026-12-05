def test_cadastro_e_login(cliente, novo_jogador):
    cabecalho, dados, id_jogador = novo_jogador()
    perfil = cliente.get("/sincronizar/meus-dados", headers=cabecalho).json()
    assert perfil["id"] == id_jogador and perfil["email"] == dados["email"]


def test_login_aceita_nome_de_usuario(cliente, novo_jogador):
    _, dados, _ = novo_jogador()
    r = cliente.post("/auth/login", json={"email": dados["nome"], "senha": dados["senha"]})
    assert r.status_code == 200


def test_senha_errada_devolve_401(cliente, novo_jogador):
    _, dados, _ = novo_jogador()
    r = cliente.post("/auth/login", json={"email": dados["email"], "senha": "errada"})
    assert r.status_code == 401


def test_senha_nao_e_gravada_em_texto_puro(novo_jogador):
    from database import conectar_banco
    _, dados, id_jogador = novo_jogador()
    conexao = conectar_banco()
    cursor = conexao.cursor()
    cursor.execute("SELECT senha FROM Jogador WHERE id = %s", (id_jogador,))
    (senha_gravada,) = cursor.fetchone()
    conexao.close()
    assert senha_gravada != dados["senha"] and senha_gravada.startswith("$2")


def test_cadastro_duplicado_devolve_400(cliente, novo_jogador):
    _, dados, _ = novo_jogador()
    repetido = dict(dados, nome=dados["nome"] + "x", telefone="1", cpf="1" + dados["cpf"])
    assert cliente.post("/auth/cadastro", json=repetido).status_code == 400


def test_rotas_protegidas_exigem_token_valido(cliente):
    assert cliente.get("/sincronizar/biblioteca").status_code in (401, 403)
    invalido = {"Authorization": "Bearer token.invalido.qualquer"}
    assert cliente.get("/sincronizar/biblioteca", headers=invalido).status_code == 401
