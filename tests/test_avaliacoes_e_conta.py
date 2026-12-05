from conftest import JOGO_PAGO


def possuir_jogo(cliente, cabecalho):
    r = cliente.post("/compras", json={"jogo_fk": JOGO_PAGO, "pagamento": "PIX"}, headers=cabecalho)
    assert r.status_code == 200


def test_avaliar_exige_possuir_o_jogo(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    r = cliente.post("/avaliacoes", json={"jogo_fk": JOGO_PAGO, "nota": 4, "comentario": "x"}, headers=cabecalho)
    assert r.status_code == 403


def test_nota_deve_ser_inteira_entre_0_e_5(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    possuir_jogo(cliente, cabecalho)
    for nota in (4.5, 6, -1):
        r = cliente.post("/avaliacoes", json={"jogo_fk": JOGO_PAGO, "nota": nota}, headers=cabecalho)
        assert r.status_code == 422
    # 4.0 chega assim do app (Kotlin Double) e é aceito como 4
    r = cliente.post("/avaliacoes", json={"jogo_fk": JOGO_PAGO, "nota": 4.0, "comentario": "bom"}, headers=cabecalho)
    assert r.status_code == 200


def test_avaliacao_unica_e_edicao_validada(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    possuir_jogo(cliente, cabecalho)
    corpo = {"jogo_fk": JOGO_PAGO, "nota": 3, "comentario": "ok"}
    assert cliente.post("/avaliacoes", json=corpo, headers=cabecalho).status_code == 200
    assert cliente.post("/avaliacoes", json=corpo, headers=cabecalho).status_code == 400
    minhas = cliente.get("/sincronizar/minhas-avaliacoes", headers=cabecalho).json()["avaliacoes"]
    id_avaliacao = minhas[0]["id_avaliacao"]
    assert cliente.put(f"/avaliacoes/{id_avaliacao}", json={"nota": 99}, headers=cabecalho).status_code == 422
    assert cliente.put(f"/avaliacoes/{id_avaliacao}", json={"nota": 5}, headers=cabecalho).status_code == 200


def test_nao_e_possivel_editar_avaliacao_de_outro(cliente, novo_jogador):
    autor, _, _ = novo_jogador()
    outro, _, _ = novo_jogador()
    possuir_jogo(cliente, autor)
    cliente.post("/avaliacoes", json={"jogo_fk": JOGO_PAGO, "nota": 3}, headers=autor)
    id_avaliacao = cliente.get("/sincronizar/minhas-avaliacoes", headers=autor).json()["avaliacoes"][0]["id_avaliacao"]
    assert cliente.put(f"/avaliacoes/{id_avaliacao}", json={"nota": 1}, headers=outro).status_code == 403


def test_xp_e_nivel_do_perfil(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    possuir_jogo(cliente, cabecalho)
    cliente.post("/avaliacoes", json={"jogo_fk": JOGO_PAGO, "nota": 5}, headers=cabecalho)
    perfil = cliente.get("/sincronizar/meus-dados", headers=cabecalho).json()
    assert perfil["xp"] == 15 and perfil["nivel"] == 1


def test_edicao_de_conta(cliente, novo_jogador):
    cabecalho, dados, _ = novo_jogador()
    assert cliente.put("/usuarios/meus-dados", json={}, headers=cabecalho).status_code == 400
    assert cliente.put("/usuarios/meus-dados", json={"senha_nova": "nova"}, headers=cabecalho).status_code == 400
    errada = {"senha_atual": "errada", "senha_nova": "nova"}
    assert cliente.put("/usuarios/meus-dados", json=errada, headers=cabecalho).status_code == 401
    certa = {"senha_atual": dados["senha"], "senha_nova": "NovaSenha2"}
    assert cliente.put("/usuarios/meus-dados", json=certa, headers=cabecalho).status_code == 200
    r = cliente.post("/auth/login", json={"email": dados["email"], "senha": "NovaSenha2"})
    assert r.status_code == 200


def test_nome_duplicado_na_edicao_devolve_400(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    _, outro, _ = novo_jogador()
    r = cliente.put("/usuarios/meus-dados", json={"nome": outro["nome"]}, headers=cabecalho)
    assert r.status_code == 400


def test_apelidos(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    outro, _, _ = novo_jogador()
    apelido = "ap_" + cabecalho["Authorization"][-8:]
    r = cliente.post("/apelidos", json={"apelido": apelido}, headers=cabecalho)
    assert r.status_code == 200
    id_apelido = r.json()["id"]
    assert cliente.post("/apelidos", json={"apelido": apelido}, headers=outro).status_code == 400
    assert cliente.delete(f"/apelidos/{id_apelido}", headers=outro).status_code == 403
    assert cliente.delete(f"/apelidos/{id_apelido}", headers=cabecalho).status_code == 200


def test_apagar_conta_mesmo_tendo_dado_presente(cliente, novo_jogador):
    comprador, dados, _ = novo_jogador()
    amigo, _, id_amigo = novo_jogador()
    cliente.post("/compras/presente", headers=comprador, json={
        "jogo_fk": JOGO_PAGO, "id_jogador_amigo": id_amigo, "pagamento": "PIX"})
    assert cliente.delete("/usuarios/minha-conta", headers=comprador).status_code == 200
    r = cliente.post("/auth/login", json={"email": dados["email"], "senha": dados["senha"]})
    assert r.status_code == 401
    # o presente continua com o amigo
    biblioteca = cliente.get("/sincronizar/biblioteca", headers=amigo).json()["biblioteca"]
    assert any(item["jogo_fk"] == JOGO_PAGO for item in biblioteca)
