SET NAMES utf8mb4;
DROP DATABASE IF EXISTS BC_Loja_Jogos_Mobile;
CREATE DATABASE BC_Loja_Jogos_Mobile
DEFAULT CHARACTER SET utf8mb4
DEFAULT COLLATE utf8mb4_general_ci;

USE BC_Loja_Jogos_Mobile;

CREATE TABLE Generos (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    genero VARCHAR(50) UNIQUE
);

CREATE TABLE Jogador (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    nome VARCHAR(150) UNIQUE,
    senha VARCHAR(255) UNIQUE,
    email VARCHAR(255) UNIQUE,
    telefone VARCHAR(15) UNIQUE,
    localizacao VARCHAR(50),
    cpf VARCHAR(14) UNIQUE
);

CREATE TABLE Jogo (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    publicadora VARCHAR(150),
    equipe_dev VARCHAR(150),
    titulo VARCHAR(255) UNIQUE,
    descricao VARCHAR(300),
    preco DECIMAL(10,2),
    data_lancamento DATE,
    classificacao_indicativa ENUM('Livre','10','12','14','16','18'),
    imagem_banner VARCHAR(255),
    imagem_thumb VARCHAR(255) -- CORRIGIDO: Removida a vírgula daqui
);

CREATE TABLE Categorizacao (
    id INTEGER PRIMARY KEY AUTO_INCREMENT UNIQUE,
    genero_fk INTEGER,
    jogo_fk INTEGER
);

ALTER TABLE Categorizacao ADD CONSTRAINT FK_Categorizacao_Genero 
    FOREIGN KEY (genero_fk) REFERENCES Generos(id);

ALTER TABLE Categorizacao ADD CONSTRAINT FK_Categorizacao_Jogo 
    FOREIGN KEY (jogo_fk) REFERENCES Jogo(id);

CREATE TABLE Biblioteca (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    jogador_fk INTEGER,
    jogo_fk INTEGER,
    data_aquisicao DATE,
    compra_fk INTEGER NULL -- compra que originou a cópia; usada para estornar só as cópias certas
);

ALTER TABLE Biblioteca ADD CONSTRAINT FK_Biblioteca_Jogador
    FOREIGN KEY (jogador_fk) REFERENCES Jogador(id);

ALTER TABLE Biblioteca ADD CONSTRAINT FK_Biblioteca_Jogo
    FOREIGN KEY (jogo_fk) REFERENCES Jogo(id);

CREATE TABLE Compras (
    id INTEGER PRIMARY KEY AUTO_INCREMENT UNIQUE,
    jogador_fk INTEGER,
    jogo_fk INTEGER,
    data_compra DATE,
    valor_total DECIMAL(10,2),
    quantia INTEGER,
    pagamento ENUM('GRATIS','PIX','CREDITO','DEBITO','BOLETO')
);

ALTER TABLE Compras ADD CONSTRAINT FK_Compra_Jogador 
    FOREIGN KEY (jogador_fk) REFERENCES Jogador(id);

ALTER TABLE Compras ADD CONSTRAINT FK_Compra_Jogo 
    FOREIGN KEY (jogo_fk) REFERENCES Jogo(id);

ALTER TABLE Biblioteca ADD CONSTRAINT FK_Biblioteca_Compra
    FOREIGN KEY (compra_fk) REFERENCES Compras(id) ON DELETE SET NULL;

CREATE TABLE Devolucao (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    compra_fk INTEGER UNIQUE,
    motivo VARCHAR(255),
    data_solicitacao DATE,
    status ENUM('PENDENTE','APROVADO','RECUSADO')
);

ALTER TABLE Devolucao ADD CONSTRAINT FK_Compra_Devolucao 
    FOREIGN KEY (compra_fk) REFERENCES Compras(id);

CREATE TABLE Avaliacao (
    id INTEGER PRIMARY KEY AUTO_INCREMENT UNIQUE,
    jogador_fk INTEGER,
    jogo_fk INTEGER,
    comentario VARCHAR(500),
    nota INTEGER,
    data_avaliacao DATE
);

ALTER TABLE Avaliacao ADD CONSTRAINT FK_Avaliacao_Jogador 
    FOREIGN KEY (jogador_fk) REFERENCES Jogador(id);

ALTER TABLE Avaliacao ADD CONSTRAINT FK_Avaliacao_Jogo 
    FOREIGN KEY (jogo_fk) REFERENCES Jogo(id);

CREATE TABLE Apelidos (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    jogador_fk INTEGER,
    apelido VARCHAR(32) UNIQUE
);

ALTER TABLE Apelidos ADD CONSTRAINT FK_Apelido_Jogador 
    FOREIGN KEY (jogador_fk) REFERENCES Jogador(id);