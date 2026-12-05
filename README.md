# Loja de Jogos Digitais (Android + API)

[![CI](https://github.com/m4nhaes/loja-jogos-android/actions/workflows/ci.yml/badge.svg)](https://github.com/m4nhaes/loja-jogos-android/actions/workflows/ci.yml)

Aplicativo Android de uma loja de jogos digitais, em Kotlin, e a API REST que o atende, em FastAPI e MySQL. O usuário navega pelo catálogo, compra jogos para si ou como presente, solicita devoluções, avalia o que possui e consulta a biblioteca e o histórico mesmo sem conexão.

> **English summary.** Android game-store app (Kotlin, Retrofit, Room) and its REST backend (FastAPI, MySQL, JWT, BCrypt). Users browse and filter the catalogue, buy games for themselves or as gifts, request refunds, review owned titles and keep their library and purchase history available offline through a local Room database synced from the API. After the course submission, defects were fixed on both sides: on the app, cleartext traffic was restricted to the local development hosts, database queries were moved off the main thread and library sync was made transactional. On the API, gift refunds, credit-card payments, quantity validation and connection handling were fixed. GitHub Actions builds the APK and runs 33 integration tests against MySQL on every push. Academic group project for the Mobile Development course (Computer Science, Universidade Veiga de Almeida, 2026).

## Funcionalidades

- Cadastro e login com token JWT, guardado no aparelho para manter a sessão.
- Home com carrosséis de jogos recomendados, mais bem avaliados e mais vendidos.
- Busca por texto com filtros de preço, gênero, classificação indicativa e data de lançamento.
- Tela do jogo com descrição, gêneros, média de notas e avaliações de outros jogadores.
- Compra com escolha da forma de pagamento e da quantidade, e compra como presente para outro jogador.
- Biblioteca, histórico de compras e avaliações disponíveis offline, sincronizados com a API e guardados no Room.
- Perfil com nível e XP calculados a partir dos jogos e das avaliações, edição de dados e exclusão de conta.

## Tecnologias

| Parte | Tecnologias |
| --- | --- |
| App (`app/`) | Kotlin, Android SDK 35 (mínimo 26), Retrofit 2 + Gson, Room 2.6 com KSP, Glide, Material Components |
| API (`backend/`) | Python, FastAPI, MySQL 8, PyJWT, Passlib (BCrypt), pytest |
| Integração contínua | GitHub Actions: build do APK e testes da API com MySQL em contêiner |

## Como executar

1. **API:** siga o passo a passo de [`backend/README.md`](backend/README.md). Em resumo: crie o banco com os scripts de `backend/bd/`, configure o `.env` e rode `uvicorn main:app --host 0.0.0.0 --port 8000`.
2. **App:** abra a raiz do repositório no Android Studio e rode no emulador. O app acessa a API em `http://10.0.2.2:8000/`, o endereço do computador visto de dentro do emulador. Para um celular físico na mesma rede, compile informando o IP do computador:

   ```bash
   ./gradlew assembleDebug -PapiBaseUrl=http://192.168.0.10:8000/
   ```

   O tráfego HTTP sem TLS só é liberado para `10.0.2.2`, `localhost` e `127.0.0.1` (`res/xml/network_security_config.xml`). Para outro IP, inclua-o nesse arquivo ou sirva a API por HTTPS.

Contas de exemplo, todas fictícias, estão em `backend/bd/Instancias_do_Banco_de_Dados_Mobile.sql`. Um exemplo é `ana@w.com`, com a senha `AnaS2025!`.

O APK de debug gerado pela integração contínua pode ser baixado na aba **Actions**, na execução mais recente.

## Correções feitas após a entrega

O histórico preserva a versão entregue. Cada correção posterior está num commit próprio, com a explicação do defeito.

**App**
- O tráfego HTTP sem criptografia era permitido para qualquer servidor, e o endereço da API estava fixo no código. Agora o endereço vem da configuração de build, e o HTTP só é permitido em ambiente local.
- Consultas ao banco local rodavam na thread principal, com `allowMainThreadQueries`, o que travava a interface.
- O logout da tela Conta deixava dados do usuário anterior no aparelho.
- A sincronização da biblioteca apagava e regravava os itens fora de uma transação e perdia capas e a data da última sessão.
- A nota da avaliação passou a ser um inteiro de 0 a 5, como no banco.
- O `gradlew.bat` estava vazio, e o `gradlew` não tinha permissão de execução.

**API:** veja a seção correspondente em [`backend/README.md`](backend/README.md).

## Limitações conhecidas

- O token fica nas `SharedPreferences` sem criptografia, e o CPF é guardado em texto puro no banco local.
- As chamadas usam callbacks do Retrofit em vez de corrotinas, e o app não tem testes automatizados.

## Créditos

Projeto acadêmico desenvolvido em grupo na disciplina de Desenvolvimento Mobile do curso de Ciência da Computação da Universidade Veiga de Almeida (2026). Este repositório é um fork do [repositório original do aplicativo](https://github.com/cassiogabriel034/Loja_De_Jogos_Digitais), mantido por [@cassiogabriel034](https://github.com/cassiogabriel034), que também fez a documentação do projeto. A API em `backend/` e as correções posteriores à entrega são de Andrey Lucas Castilho Manhães.

## Licença

Todos os direitos reservados. O código está publicado apenas para consulta; não é concedida licença de uso, cópia, modificação ou distribuição.
