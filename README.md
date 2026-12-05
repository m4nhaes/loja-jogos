# API da Loja de Jogos Digitais

API REST em FastAPI e MySQL que serve o aplicativo Android da loja de jogos: catálogo com busca e filtros, cadastro e login com JWT, compras, presentes, devoluções, avaliações, apelidos e endpoints de sincronização para o banco local (Room) do app.

> **English summary.** REST API (FastAPI + MySQL) backing an Android game-store app: catalogue search with filters, JWT sign-up and login with BCrypt-hashed passwords, purchases, gifts, refunds within seven days, reviews and sync endpoints that feed the app's offline database. After the course submission, defects found by testing were fixed: a refund of a gift deleted the buyer's own copies, credit-card purchases from the app always failed because of an accented enum value, negative quantities were accepted, a missing import turned every 404 into a 500, and failed profile edits leaked database connections. A pytest suite of 33 integration tests runs against a real MySQL database. Academic group project for the Mobile Development course (Computer Science, Universidade Veiga de Almeida, 2026).

## Endpoints

| Grupo | Rotas | Autenticação |
| --- | --- | --- |
| Catálogo | `GET /jogos` (busca por texto, preço, gênero, classificação e data), `GET /jogos/{id}`, `GET /jogos/recomendados`, `GET /jogos/mais-avaliados`, `GET /jogos/mais-vendidos` | não |
| Autenticação | `POST /auth/cadastro`, `POST /auth/login` | não |
| Compras | `POST /compras`, `POST /compras/presente`, `POST /biblioteca/{id_jogo}/presentear` | JWT |
| Devoluções | `POST /devolucoes/{id_compra}` (aprovada automaticamente em até 7 dias) | JWT |
| Avaliações | `POST /avaliacoes`, `PUT /avaliacoes/{id}` | JWT |
| Conta | `PUT /usuarios/meus-dados`, `DELETE /usuarios/minha-conta`, `POST/PUT/DELETE /apelidos` | JWT |
| Sincronização | `GET /sincronizar/biblioteca`, `/historico-compras`, `/minhas-avaliacoes`, `/meus-dados` | JWT |

Com a API rodando, a documentação interativa gerada pelo FastAPI fica em `http://localhost:8000/docs`.

## Como executar

Requisitos: Python 3.10 ou superior e MySQL 8.

```bash
python -m venv venv
source venv/bin/activate          # no Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # preencha usuário, senha e uma SECRET_KEY aleatória
mysql -u root -p < bd/BC_Loja_Jogos_Mobile.sql
mysql -u root -p < bd/Instancias_do_Banco_de_Dados_Mobile.sql
python rehash_senhas.py           # converte as senhas de exemplo para BCrypt

uvicorn main:app --host 0.0.0.0 --port 8000
```

O emulador Android acessa o computador pelo endereço `10.0.2.2`, que é o padrão do aplicativo. Num celular físico, use o IP do computador na rede local.

## Testes

```bash
pip install -r requirements-dev.txt
tests/preparar_banco.sh -u root -p   # recria o banco de exemplo
python -m pytest
```

São 33 testes de integração que exercitam a API pelo `TestClient` do FastAPI contra o MySQL configurado no `.env`. Cada teste cadastra o próprio jogador, de modo que a suíte pode ser repetida sem recriar o banco. **Use um banco de teste**, porque os testes gravam dados.

## Estrutura

```
main.py              registro dos routers
routers/             catálogo, autenticação, transações, conta e sincronização
models.py            modelos Pydantic de entrada, com as validações
security.py          hash BCrypt e emissão/validação de tokens JWT
database.py          conexão com o MySQL a partir do .env
rehash_senhas.py     migração das senhas de exemplo para BCrypt
bd/                  esquema e dados de exemplo (jogadores fictícios)
tests/               testes de integração
```

## Correções feitas após a entrega

Cada correção está num commit próprio, com a explicação do defeito.

- Devolver um presente apagava todas as cópias do jogo na biblioteca do **comprador**, e o presenteado ficava com o jogo. A biblioteca passou a registrar a compra de origem de cada cópia (`compra_fk`).
- Toda compra no crédito feita pelo app falhava com erro 500: o app envia `CRÉDITO`, com acento, e a coluna é um `ENUM('CREDITO', ...)`.
- A compra aceitava quantidade zero ou negativa, gerando valor negativo. O presente cobrava várias cópias e entregava uma só.
- `GET /jogos/{id}` com id inexistente devolvia 500 em vez de 404, porque faltava um import.
- A edição de perfil não fechava a conexão com o banco quando recusava a requisição.
- A nota da avaliação (coluna `INTEGER`) aceitava 4,5, gravado como 5, e a edição aceitava qualquer valor.
- A API iniciava sem `SECRET_KEY`, e o erro de compra expunha mensagens internas do MySQL.

## Limitações conhecidas

- O CPF é armazenado e devolvido em texto puro, e o token dura 30 dias sem possibilidade de revogação.
- Não há limite de tentativas de login nem paginação nas listagens.
- O acesso ao banco é síncrono, com uma conexão por requisição e sem pool.

## Créditos

Projeto acadêmico desenvolvido em grupo na disciplina de Desenvolvimento Mobile do curso de Ciência da Computação da Universidade Veiga de Almeida (2026). O aplicativo Android que consome esta API está em [cassiogabriel034/Loja_De_Jogos_Digitais](https://github.com/cassiogabriel034/Loja_De_Jogos_Digitais).

## Licença

Todos os direitos reservados. O código está publicado apenas para consulta; não é concedida licença de uso, cópia, modificação ou distribuição.
