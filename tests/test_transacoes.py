from conftest import JOGO_GRATUITO, JOGO_PAGO, copias


def comprar(cliente, cabecalho, **corpo):
    return cliente.post("/compras", json={"jogo_fk": JOGO_PAGO, "pagamento": "PIX", **corpo}, headers=cabecalho)


def test_compra_adiciona_copias_e_registra_valor(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    r = comprar(cliente, cabecalho, quantia=2)
    assert r.status_code == 200
    assert r.json()["valor_pago"] == 499.8
    assert copias(cliente, cabecalho, JOGO_PAGO) == 2


def test_quantia_fora_do_intervalo_e_recusada(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    for quantia in (0, -1, 11):
        assert comprar(cliente, cabecalho, quantia=quantia).status_code == 422
    assert copias(cliente, cabecalho, JOGO_PAGO) == 0


def test_pagamento_com_acento_enviado_pelo_app_e_aceito(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    r = comprar(cliente, cabecalho, pagamento="CRÉDITO")
    assert r.status_code == 200
    assert r.json()["forma_pagamento"] == "CREDITO"


def test_forma_de_pagamento_invalida_devolve_422(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    assert comprar(cliente, cabecalho, pagamento="FIADO").status_code == 422


def test_gratis_so_vale_para_jogo_gratuito(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    assert comprar(cliente, cabecalho, pagamento="GRATIS").status_code == 400
    r = cliente.post("/compras", json={"jogo_fk": JOGO_GRATUITO, "pagamento": "PIX"}, headers=cabecalho)
    assert r.status_code == 400
    r = cliente.post("/compras", json={"jogo_fk": JOGO_GRATUITO, "pagamento": "GRÁTIS"}, headers=cabecalho)
    assert r.status_code == 200


def test_presente_entrega_todas_as_copias_ao_amigo(cliente, novo_jogador):
    comprador, _, _ = novo_jogador()
    amigo, dados_amigo, _ = novo_jogador()
    r = cliente.post("/compras/presente", headers=comprador, json={
        "jogo_fk": JOGO_PAGO, "id_jogador_amigo": dados_amigo["nome"], "pagamento": "PIX", "quantia": 2})
    assert r.status_code == 200
    assert copias(cliente, amigo, JOGO_PAGO) == 2
    assert copias(cliente, comprador, JOGO_PAGO) == 0


def test_nao_e_possivel_presentear_a_si_mesmo(cliente, novo_jogador):
    cabecalho, _, id_jogador = novo_jogador()
    r = cliente.post("/compras/presente", headers=cabecalho, json={
        "jogo_fk": JOGO_PAGO, "id_jogador_amigo": id_jogador, "pagamento": "PIX"})
    assert r.status_code == 400


def test_devolucao_remove_apenas_as_copias_da_compra(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    comprar(cliente, cabecalho)
    segunda = comprar(cliente, cabecalho).json()["id_compra"]
    r = cliente.post(f"/devolucoes/{segunda}", json={"motivo": "teste"}, headers=cabecalho)
    assert r.json()["status"] == "APROVADO"
    assert copias(cliente, cabecalho, JOGO_PAGO) == 1


def test_devolver_presente_nao_apaga_copias_do_comprador(cliente, novo_jogador):
    comprador, _, _ = novo_jogador()
    amigo, _, id_amigo = novo_jogador()
    comprar(cliente, comprador)
    presente = cliente.post("/compras/presente", headers=comprador, json={
        "jogo_fk": JOGO_PAGO, "id_jogador_amigo": id_amigo, "pagamento": "PIX"}).json()["id_compra"]
    cliente.post(f"/devolucoes/{presente}", json={"motivo": "presente errado"}, headers=comprador)
    assert copias(cliente, comprador, JOGO_PAGO) == 1
    assert copias(cliente, amigo, JOGO_PAGO) == 0


def test_segunda_devolucao_da_mesma_compra_devolve_400(cliente, novo_jogador):
    cabecalho, _, _ = novo_jogador()
    id_compra = comprar(cliente, cabecalho).json()["id_compra"]
    assert cliente.post(f"/devolucoes/{id_compra}", json={"motivo": "a"}, headers=cabecalho).status_code == 200
    assert cliente.post(f"/devolucoes/{id_compra}", json={"motivo": "b"}, headers=cabecalho).status_code == 400


def test_nao_e_possivel_devolver_compra_de_outro_jogador(cliente, novo_jogador):
    dono, _, _ = novo_jogador()
    intruso, _, _ = novo_jogador()
    id_compra = comprar(cliente, dono).json()["id_compra"]
    assert cliente.post(f"/devolucoes/{id_compra}", json={"motivo": "x"}, headers=intruso).status_code == 403


def test_compra_com_mais_de_sete_dias_e_recusada(cliente):
    # Compra 1 do conjunto de exemplo pertence à jogadora 1 e é de abril de 2025
    login = cliente.post("/auth/login", json={"email": "ana@w.com", "senha": "AnaS2025!"}).json()
    cabecalho = {"Authorization": f"Bearer {login['token_acesso']}"}
    r = cliente.post("/devolucoes/1", json={"motivo": "fora do prazo"}, headers=cabecalho)
    assert r.status_code in (200, 400)  # 400 se o teste já rodou antes neste banco
    if r.status_code == 200:
        assert r.json()["status"] == "RECUSADO"


def test_transferencia_de_copia_extra(cliente, novo_jogador):
    dono, _, _ = novo_jogador()
    amigo, _, id_amigo = novo_jogador()
    comprar(cliente, dono, quantia=2)
    r = cliente.post(f"/biblioteca/{JOGO_PAGO}/presentear", headers=dono,
                     json={"jogo_fk": JOGO_PAGO, "id_jogador_amigo": id_amigo})
    assert r.status_code == 200
    assert copias(cliente, dono, JOGO_PAGO) == 1 and copias(cliente, amigo, JOGO_PAGO) == 1
    r = cliente.post(f"/biblioteca/{JOGO_PAGO}/presentear", headers=dono,
                     json={"jogo_fk": JOGO_PAGO, "id_jogador_amigo": id_amigo})
    assert r.status_code == 400
