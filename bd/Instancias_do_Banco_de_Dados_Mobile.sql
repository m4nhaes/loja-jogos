-- ============================================================================
-- INSTÂNCIAS DE DADOS ADAPTADAS PARA O ESQUEMA "BC_Loja_Jogos_Mobile" (A4 MOBILE)
-- ----------------------------------------------------------------------------
-- Baseado no script original de instâncias do trabalho A4 - SQL
-- (banco BC_Loja_Digital_de_Jogos). Principais adaptações estruturais:
--
--   1) Jogo.publicadora e Jogo.equipe_dev deixam de ser tabelas próprias
--      (Publicadora / EquipeDev) e passam a ser colunas VARCHAR diretas em
--      Jogo, conforme o novo esquema. Para não perder o relacionamento real
--      entre jogos, publicadoras e estúdios, esses nomes são reconstruídos
--      com o apoio de tabelas TEMPORARY (existem só durante a execução do
--      script e são descartadas ao final da Seção 4).
--   2) As tabelas Pessoa_Fisica, Pessoa_Juridica, Telefones, Dados_bancarios
--      e Membros não têm correspondente no escopo Mobile (elas só
--      detalhavam a Publicadora) e foram removidas.
--   3) Jogador ganhou a coluna "senha" (VARCHAR(255)), exigida pelo novo
--      esquema.
--   4) A nova tabela Biblioteca (posse efetiva do jogo pelo jogador) foi
--      incluída e é populada a partir de Compras/Devolucao.
-- ============================================================================

USE BC_Loja_Jogos_Mobile;

-- Garante que os acentos sejam lidos como UTF-8 mesmo em clientes configurados com latin1 (padrão em muitas instalações no Windows)
SET NAMES utf8mb4;

-- ============================================================================
-- 1. RESET DETERMINÍSTICO DE ESTADO (IDEMPOTÊNCIA)
-- ============================================================================

DROP TEMPORARY TABLE IF EXISTS Jogo_Staging, EquipeDev_Temp, Publicadora_Temp;

SET FOREIGN_KEY_CHECKS = 0;

TRUNCATE TABLE Apelidos;
TRUNCATE TABLE Avaliacao;
TRUNCATE TABLE Devolucao;
TRUNCATE TABLE Biblioteca;
TRUNCATE TABLE Compras;
TRUNCATE TABLE Categorizacao;
TRUNCATE TABLE Jogo;
TRUNCATE TABLE Jogador;
TRUNCATE TABLE Generos;

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================================================
-- 2. POPULAÇÃO DAS TABELAS MAESTRAS PRIMÁRIAS
-- ============================================================================

INSERT INTO Generos (id, genero) VALUES
(1, 'Ação'), (2, 'RPG'), (3, 'Aventura'), (4, 'Estratégia'), (5, 'Simulação'),
(6, 'Corrida'), (7, 'Esporte'), (8, 'Terror'), (9, 'Puzzle'), (10, 'FPS'),
(11, 'Sandbox'), (12, 'MOBA');

-- Perfil de Consumo (1-5: Baleias | 6-20: Golfinhos | 21-40: Peixinhos | 41-50: F2P)
-- Versão Otimizada: Cada jogador agora possui uma senha única e personalizada.
INSERT INTO Jogador (id, nome, senha, email, telefone, localizacao, cpf) VALUES
(1,'Ana Silva','AnaS2025!','ana@w.com','1191','SP','101'),
(2,'Bruno Lima','Março#88','bruno@w.com','1192','RJ','102'),
(3,'Carlos Reis','ReisCarlos99','carlos@w.com','1193','MG','103'),
(4,'Daniela S.','Dani*S123','daniel@w.com','1194','PR','104'),
(5,'Eduardo M.','EduM_pass@','edu@w.com','1195','SC','105'),
(6,'Fernanda R.','Nanda#456','fer@d.com','1196','SP','106'),
(7,'Gabriel C.','GabiBiel77','gabi@d.com','1197','RJ','107'),
(8,'Heloisa P.','Helo_2024','helo@d.com','1198','MG','108'),
(9,'Igor Dias','DiasIgor00','igor@d.com','1199','RS','109'),
(10,'Julia N.','Ju@Novaes!','ju@d.com','1190','PR','110'),
(11,'Kevin L.','KevL_991','kevin@d.com','1181','SP','111'),
(12,'Lara F.','LaraF_#20','lara@d.com','1182','RJ','112'),
(13,'Murilo Q.','Muri_Queiroz','mu@d.com','1183','MG','113'),
(14,'Nina Rosa','RosaNina*7','nina@d.com','1184','BA','114'),
(15,'Otavio B.','Ota_Barbosa','otavio@d.com','1185','CE','115'),
(16,'Paula T.','PaulaTeix#','paula@d.com','1186','PE','116'),
(17,'Quiteria','Qui_1717!','qui@d.com','1187','DF','117'),
(18,'Rafael M.','RafaM_pass','rafa@d.com','1188','GO','118'),
(19,'Sabrina V.','Sabri_Viana','sab@d.com','1189','ES','119'), -- CORRIGIDO AQUI ('129' -> '119')
(20,'Tiago K.','TiagoK_888','tiago@d.com','1180','AM','120'),
(21,'Ulysses F.','Uly_Freitas','uly@m.com','1171','SP','121'),
(22,'Valeria J.','Val_Jesus#','val@m.com','1172','RJ','122'),
(23,'Wagner P.','Wag_Pass99','wag@m.com','1173','MG','123'),
(24,'Xavier L.','Xavi_Lima!','xav@m.com','1174','RS','124'),
(25,'Yuri G.','YuriG_2026','yuri@m.com','1175','PR','125'),
(26,'Zeca S.','ZecaSantos*','zeca@m.com','1176','SC','126'),
(27,'Alice R.','Alice_Ramos','alice@m.com','1177','BA','127'),
(28,'Bernardo','Ber_Nardo12','ber@m.com','1178','CE','128'),
(29,'Clara M.','ClaraM_77*','clara@m.com','1179','PE','129'),
(30,'Davi H.','DaviH_9900','davi@m.com','1170','DF','130'),
(31,'Elena V.','ElenaV_pass','elena@m.com','1161','GO','131'),
(32,'Felipe B.','FelipeB#32','feli@m.com','1162','ES','132'),
(33,'Giovanna','Gio_Vanna!!','gi@m.com','1163','AM','133'),
(34,'Heitor T.','Heitor_Torres','hei@m.com','1164','PA','134'),
(35,'Igor M.','IgorM_Melo','igorm@m.com','1165','MT','135'),
(36,'Julia R.','JuliaR_Rocha','juliar@m.com','1166','MS','136'),
(37,'Kevin M.','KevinM_Martins','kevinm@m.com','1167','AL','137'),
(38,'Livia F.','LiviaF_Fonseca','liv@m.com','1168','PB','138'),
(39,'Mateus P.','MateusP_Pinto','mat@m.com','1169','RN','139'),
(40,'Nicole S.','NicoleS_Souza','nic@m.com','1160','SE','140'),
(41,'Arthur O.','ArthurO_Oliveira','art@f.com','1151','SP','141'),
(42,'Beatriz','Bia_Triz123','bia@f.com','1152','RJ','142'),
(43,'Caio X.','CaioX_Xavier','caio@f.com','1153','MG','143'),
(44,'Diana R.','DianaR_Ribeiro','diana@f.com','1154','RS','144'),
(45,'Erick L.','ErickL_Lima','erick@f.com','1155','PR','145'),
(46,'Flavia M.','FlaviaM_Mendes','flav@f.com','1156','SC','146'),
(47,'Guilherme','Gui_Lherme99','gui@f.com','1157','BA','147'),
(48,'Helena F.','HelenaF_Ferreira','hele@f.com','1158','CE','148'),
(49,'Ian Costa','Ian_Costa2025','ian@f.com','1159','PE','149'),
(50,'Yasmin B.','YasminB_Borges','yas@f.com','1150','DF','150');

INSERT INTO Apelidos (id, jogador_fk, apelido) VALUES
(1,1,'AnaWhale'),(2,2,'BrunoWhale'),(3,3,'CarlosWhale'),(4,4,'DanielaWhale'),(5,5,'EduWhale'),
(6,6,'FerDolphin'),(7,7,'GabiDolphin'),(8,8,'HeloDolphin'),(9,9,'IgorDolphin'),(10,10,'JuDolphin'),
(11,11,'KevinDolphin'),(12,12,'LaraDolphin'),(13,13,'MuDolphin'),(14,14,'NinaDolphin'),(15,15,'OtavioDolphin'),
(16,16,'PaulaDolphin'),(17,17,'QuiDolphin'),(18,18,'RafaDolphin'),(19,19,'SabDolphin'),(20,20,'TiagoDolphin'),
(21,21,'UlyMinnow'),(22,22,'ValMinnow'),(23,23,'WagMinnow'),(24,24,'XavMinnow'),(25,25,'YuriMinnow'),
(26,26,'ZecaMinnow'),(27,27,'AliceMinnow'),(28,28,'BerMinnow'),(29,29,'ClaraMinnow'),(30,30,'DaviMinnow'),
(31,31,'ElenaMinnow'),(32,32,'FeliMinnow'),(33,33,'GiMinnow'),(34,34,'HeiMinnow'),(35,35,'IgorMinnow'),
(36,36,'JuMinnow'),(37,37,'KevinMinnow'),(38,38,'LivMinnow'),(39,39,'MatMinnow'),(40,40,'NicMinnow'),
(41,41,'ArthurF2P'),(42,42,'BiaF2P'),(43,43,'CaioF2P'),(44,44,'DianaF2P'),(45,45,'ErickF2P'),
(46,46,'FlavF2P'),(47,47,'GuiF2P'),(48,48,'HeleF2P'),(49,49,'IanF2P'),(50,50,'YasminF2P');

-- ============================================================================
-- 3. ESTRUTURAS TEMPORÁRIAS DE APOIO PARA DENORMALIZAÇÃO (PUBLICADORA / EQUIPE_DEV)
-- ============================================================================
-- No esquema Mobile, Jogo.publicadora e Jogo.equipe_dev já chegam como texto.
-- As tabelas abaixo são TEMPORARY (visíveis só nesta sessão) e existem
-- apenas para resolver, na Seção 4, o nome correspondente a cada jogo —
-- elas não fazem parte do esquema final e são descartadas ao fim da Seção 4.

CREATE TEMPORARY TABLE Publicadora_Temp (
    id INTEGER PRIMARY KEY,
    nome VARCHAR(150),
    email VARCHAR(255)
);

-- Segmentação de 100 Publicadoras Reais (1-5: Gigantes AAA | 6-20: Médias AA | 21-100: Indies de Quarto)
INSERT INTO Publicadora_Temp (id, nome, email) VALUES
(1,'Electronic Arts','contact@ea.com'),(2,'Ubisoft Entertainment','contact@ubisoft.com'),(3,'Sony Interactive Entertainment','publishing@playstation.sony.com'),(4,'Activision Blizzard','support@activisionblizzard.com'),(5,'Take-Two Interactive','corporate@taketwo.com'),
(6,'Blizzard Entertainment','noreply@blizzard.com'),(7,'Focus Entertainment','contact@focus-ent.com'),(8,'Devolver Digital','hello@devolver.com'),(9,'Team17','help@team17.com'),(10,'Paradox Interactive','info@paradoxplaza.com'),
(11,'Annapurna Interactive','contact@annapurna.games'),(12,'PlayWay S.A.','office@playway.com'),(13,'Saber Interactive','biz@saber3d.com'),(14,'Rebellion','contact@rebellion.co.uk'),(15,'THQ Nordic','office@thqnordic.com'),
(16,'505 Games','support@505games.com'),(17,'SEGA','publishing@sega.com'),(18,'Aerosoft GmbH','info@aerosoft.de'),(19,'Raw Fury','hail@rawfury.com'),(20,'Kalypso Media','support@kalypsomedia.com');

INSERT INTO Publicadora_Temp (id, nome, email) VALUES
(21,'Team Cherry','contact@teamcherry.com.au'),(22,'Supergiant Games','info@supergiantgames.com'),(23,'Re-Logic','support@re-logic.com'),(24,'Innersloth','hello@innersloth.com'),(25,'Unknown Worlds','biz@unknownworlds.com'),
(26,'Facepunch Studios','contact@facepunch.com'),(27,'Wube Software','support@factorio.com'),(28,'Pocketpair','contact@pocketpair.jp'),(29,'Iron Gate Studio','info@irongatestudio.se'),(30,'Kinetic Games','contact@kineticgames.co.uk'),
(31,'Ludeon Studios','support@ludeon.com'),(32,'Ghost Ship Games','contact@ghostship.dk'),(33,'poncle','vampire@poncle.co.uk'),(34,'Mega Crit','support@megacrit.com'),(35,'ConcernedApe','business@stardewvalley.net'),
(36,'Sabotage Studio','info@sabotagestudio.com'),(37,'Extremely OK Games','contact@exok.com'),(38,'LocalThunk','balatro@localthunk.com'),(39,'Motion Twin','contact@motion-twin.com'),(40,'Sloclap','contact@sloclap.com'),
(41,'Finji','hello@finji.co'),(42,'Red Hook Studios','support@redhookgames.com'),(43,'Chucklefish','business@chucklefish.org'),(44,'Subset Games','contact@subsetgames.com'),(45,'Fellow Traveller','info@fellowtraveller.games'),
(46,'Hopoo Games','support@hopoogames.com'),(47,'No More Robots','hello@nomorerobots.io'),(48,'New Blood Interactive','freshblood@newblood.games'),(49,'GSC Game World','support@gsc-game.com'),(50,'Playism','info@playism-games.com'),
(51,'Acid Nerve','contact@acidnerve.com'),(52,'Arrowhead Game Studios','biz@arrowheadgs.com'),(53,'Behemoth','support@thebehemoth.com'),(54,'Bithell Games','info@bithellgames.com'),(55,'Blobber Team','contact@blooberoficial.pl'),
(56,'BlueTwelve Studio','stray@b12.st'),(57,'Brace Yourself Games','info@byg.com'),(58,'Cellar Door Games','support@cellardoorgames.com'),(59,'Croteam','contact@croteam.com'),(60,'Crytek','publishing@crytek.com'),
(61,'Defiant Development','support@defiant.com'),(62,'Digital Sun','info@digitalsun.com'),(63,'EisVine','contact@eisvine.de'),(64,'Ember Lab','support@emberlab.com'),(65,'Endnight Games','info@endnightgames.com'),
(66,'Evil Empire','contact@evilempires.com'),(67,'FireFly Studios','support@fireflyworlds.com'),(68,'Frictional Games','contact@frictionalgames.com'),(69,'Frogwares','support@frogwares.com'),(70,'Giant Sparrow','info@giantsparrow.com'),
(71,'Hangar 13','contact@hangar13.com'),(72,'Heart Machine','support@heartmachine.com'),(73,'Hinterland Studio','info@hinterlandgames.com'),(74,'Image & Form','contact@imageform.se'),(75,'IO Interactive','publishing@ioi.dk'),
(76,'Ironwood Studios','info@ironwood.games'),(77,'Kle Entertainment','support@klei.com'),(78,'League of Geeks','biz@leagueofgeeks.com'),(79,'Mantis Shrimp','contact@mantisshrimp.com'),(80,'Massive Monster','lamb@massivemonster.co'),
(81,'MDHR Studio','cuphead@studiomdhr.com'),(82,'Mighty Yell','hello@mightyyell.com'),(83,'Miju Games','support@mijugames.com'),(84,'Minit Team','contact@minitgame.com'),(85,'Mojang Studios','biz@mojang.com'),
(86,'Mojo Bones','info@mojobones.co.uk'),(87,'Nerial','hello@nerial.co.uk'),(88,'Nightdive Studios','info@nightdivestudios.com'),(89,'Ninja Theory','contact@ninjatheory.com'),(90,'Nomada Studio','gris@nomada.studio'),
(91,'Okomotive','support@okomotive.ch'),(92,'Outerloop Games','info@outerloopgames.com'),(93,'Outlast Team','contact@redbarrelsgames.com'),(94,'Overkill','support@overkillsoftware.com'),(95,'Owlcat Games','info@owlcat.games'),
(96,'Ska Studios','support@ska-studios.com'),(97,'System Era Soft','biz@systemera.net'),(98,'Team Meat','meat@supermeatboy.com'),(99,'Toby Fox','undertale@tobyfox.com'),(100,'Villa Gorilla','contact@villagorilla.com');

CREATE TEMPORARY TABLE EquipeDev_Temp (
    id INTEGER PRIMARY KEY,
    public_fk INTEGER,
    nome VARCHAR(150),
    tamanho INTEGER
);

-- Estúdios Internos AAA (Múltiplas Equipes por Publicadora)
INSERT INTO EquipeDev_Temp (id, public_fk, nome, tamanho) VALUES
(1,1,'Respawn Entertainment',115),(2,1,'DICE',140),(3,1,'BioWare',95),(4,1,'EA Sports',210),
(5,2,'Ubisoft Montreal',350),(6,2,'Ubisoft Toronto',180),(7,2,'Ubisoft Paris',120),(8,2,'Massive Entertainment',160),
(9,3,'Naughty Dog',150),(10,3,' Santa Monica Studio',135),(11,3,'Insomniac Games',190),(12,3,'Guerrilla Games',145),
(13,4,'Infinity Ward',165),(14,4,'Treyarch',130),(15,4,'Sledgehammer Games',110),(16,4,'Blizzard Team 1',250),
(17,5,'Rockstar North',420),(18,5,'Visual Concepts',115),(19,5,'Firaxis Games',85),(20,5,'Hangar 13',90);

-- Estúdios de Orçamento Médio (AA)
INSERT INTO EquipeDev_Temp (id, public_fk, nome, tamanho) VALUES
(21,6,'Blizzard Team 2',110),(22,6,'Blizzard Team 3',95),(23,7,'Deck13 Interactive',65),(24,8,'Massive Monster',22),(25,9,'Team17 Digital',75),(26,10,'Paradox Dev Studio',90),
(27,11,'BlueTwelve Studio',15),(28,12,'Red Dot Games',28),(29,13,'Saber Russia',110),(30,14,'Rebellion Developments',85),(31,15,'Piranha Bytes',35),(32,16,'Kunos Simulazioni',30),
(33,17,'Ryu Ga Gotoku Studio',120),(34,18,'Fernbus Dev Team',18),(35,19,'Fury Studios',25),(36,20,'Realmforge Studios',40),(37,7,'Asobo Studio',80),(38,11,'Mobius Digital',12),
(39,13,'4A Games',140),(40,14,'Rebellion Oxford',25);

-- Estúdios Indies Solitários (IDs 41 a 120 - Vinculados às Publicadoras 21-100)
INSERT INTO EquipeDev_Temp (id, public_fk, nome, tamanho) SELECT id+20, id, CONCAT(nome, ' Dev Team'), 4 FROM Publicadora_Temp WHERE id >= 21 AND id <= 100;

-- ============================================================================
-- 4. CATALOGAÇÃO DE JOGOS REAIS DA STEAM (REDUZIDO PARA 25 JOGOS)
-- ============================================================================

CREATE TEMPORARY TABLE Jogo_Staging (
    id INTEGER PRIMARY KEY,
    public_fk INTEGER,
    equipe_dev_fk INTEGER,
    titulo VARCHAR(255),
    descricao VARCHAR(300),
    preco DECIMAL(10,2),
    data_lancamento DATE,
    classificacao_indicativa ENUM('Livre','10','12','14','16','18'),
    imagem_banner VARCHAR(255),
    imagem_thumb VARCHAR(255)
);

INSERT INTO Jogo_Staging (id, public_fk, equipe_dev_fk, titulo, descricao, preco, data_lancamento, classificacao_indicativa, imagem_banner, imagem_thumb) VALUES
(1,1,1,'Star Wars Jedi: Survivor','Aventura de ação em terceira pessoa galáctica',199.90,'2023-04-28','14', 'https://drive.google.com/uc?export=download&id=1bolf5IsHWC0RjxxXtgGkz5mxbgVCuR3g', 'https://drive.google.com/uc?export=download&id=1Vy5v83qZ-b76xBicjEWLSPcYzVCsBxyF'),
(2,1,2,'Battlefield 2042','FPS militar focado em guerra total multiplayer',229.90,'2021-11-19','16', 'https://drive.google.com/uc?export=download&id=12Y-PNG3pxzkUkm5x4vH7lc1rqwUmQwuB', 'https://drive.google.com/uc?export=download&id=1qFKhX9G2FPdPMDPTbnrGhnsmSl1s3K_T'),
(3,1,3,'Mass Effect Legendary Edition','Edição remasterizada da aclamada trilogia de RPG',29.90,'2021-05-14','14', 'https://drive.google.com/uc?export=download&id=1MNW0rs_WKIckeERwMYv0EOQDdWPmrTwp', 'https://drive.google.com/uc?export=download&id=12WvKV3VtKPiCrHn9NyrTpVqAJ_chFPmz'),
(4,1,4,'EA SPORTS FC 24','Simulador de futebol profissional autêntico',249.90,'2023-09-29','Livre', 'https://drive.google.com/uc?export=download&id=1rqKsuIRaWXxkHh0WR324uOxYdaqz__Nd', 'https://drive.google.com/uc?export=download&id=16pcxFgo3HWn5D4bWjrPR6QxqHBpxjg8E'),
(5,1,1,'Apex Legends','Battle royale tático de heróis gratuito',0.00,'2019-02-04','14', 'https://drive.google.com/uc?export=download&id=1zg9xT_I0XAt_Bfk4mW18a7BZw7ftrQtZ', 'https://drive.google.com/uc?export=download&id=1ZIFwC-ZVYKFhQOXQT3729r4vCiBY0VCI'),
(6,2,5,'Assassin\'s Creed Valhalla','RPG de ação em mundo aberto na era Viking',199.90,'2020-11-10','18', 'https://drive.google.com/uc?export=download&id=1sWPbzW7brpotRV440L1uRseiRw193-av', 'https://drive.google.com/uc?export=download&id=1Ulg8gSXmHNsP-FcKBKo9zJOUeielSyxs'),
(7,2,6,'Far Cry 6','Shooter em mundo aberto contra regime ditatorial',249.90,'2021-10-07','18', 'https://drive.google.com/uc?export=download&id=1Y2jF2I3CsYkPAjUkx5tDmHK9qQBMU6cq', 'https://drive.google.com/uc?export=download&id=1HHdWmL7TAU-aWBqm8maprh3S-5XaJ17V'),
(8,2,7,'The Crew Motorfest','Festival de cultura automotiva em mundo aberto',149.90,'2023-09-14','Livre', 'https://drive.google.com/uc?export=download&id=1x1oaye1LUFlZlIYiGgkneBmvhJS5VoiS', 'https://drive.google.com/uc?export=download&id=18RqiH26GjAr5B1cKtrHMC2oqskF5HLnf'),
(9,2,8,'Avatar: Frontiers of Pandora','Aventura em primeira pessoa no mundo de Pandora',79.90,'2023-12-07','14', 'https://drive.google.com/uc?export=download&id=1QHEHNfbFiCpZke98wOjaCmyc3kQyA4ZQ', 'https://drive.google.com/uc?export=download&id=1xFIE8yyoDSJ6nzIYahNVNMdNvB8kqgAe'),
(10,2,5,'Skull and Bones','O Fracasso AAA: Simulação naval de pirataria',250.00,'2024-02-16','16', 'https://drive.google.com/uc?export=download&id=1gpWiDUWPtAfxMvG_umpyW3FHtPjG383J', 'https://drive.google.com/uc?export=download&id=1kB5Q9MUoJKrqeFYS2MofWSRRViDJV6K9'),
(11,3,10,'God of War','Jornada mitológica nórdica mítica de Kratos',199.90,'2022-01-14','18', 'https://drive.google.com/uc?export=download&id=1AU5a1h0GL22rTimWfWQ9e0AFFaDwuDyv', 'https://drive.google.com/uc?export=download&id=1Y7ftbI0BXhLRC3oiygsaXVoibBvzyILG'),
(12,3,11,'Marvel\'s Spider-Man Remastered','Ação cinematográfica balançando por Nova York',249.90,'2022-08-12','12', 'https://drive.google.com/uc?export=download&id=1Iv1qa-d603ViZKa5ZJ5-MQupttutK2Xj', 'https://drive.google.com/uc?export=download&id=1nfYcFJdvFygDk0HKN3IL8Y1c_eeoLljD'),
(13,3,12,'Horizon Zero Dawn','Exploração de mundo aberto pós-apocalíptico de máquinas',169.90,'2020-08-07','14', 'https://drive.google.com/uc?export=download&id=1nRLgXf80Dm9L16QgJb52RK7yecszMDfh', 'https://drive.google.com/uc?export=download&id=14I-4PlJsihchl9Ffg7LIhAl6nmvQHqMm'),
(14,3,9,'The Last of Us Part I','Aventura narrativa emotional de sobrevivência',249.90,'2023-03-28','18', 'https://drive.google.com/uc?export=download&id=1BAdpItJmU_UfdtyjiVeyKcBoud0X35Fd', 'https://drive.google.com/uc?export=download&id=177bnHu0DdeV7feEcthVGUSrcjfO3I5zY'),
(15,3,9,'Uncharted: Legacy of Thieves Collection','Compilado de aventuras caça ao tesouro remasterizadas',189.90,'2022-10-19','14', 'https://drive.google.com/uc?export=download&id=1WRZ_a7-4wFhcW7QC7Ay3Cm30TNMIsZ1c', 'https://drive.google.com/uc?export=download&id=1I4wL5zQCLp2DcWsNS4EfLKsYK8bAMdP5'),
(16,4,13,'Call of Duty: Modern Warfare III','Campanha militar de tiro em primeira pessoa',219.90,'2023-11-10','18', 'https://drive.google.com/uc?export=download&id=12yQI3_y37Ge0AR-00UEh_wPvqOcM4CLK', 'https://drive.google.com/uc?export=download&id=1eGK2YIDUKxVFCXVEO0LkpezrAQzHzLIq'),
(17,4,13,'Call of Duty: Warzone','Plataforma de Battle Royale em larga escala massiva',0.00,'2020-03-10','18', 'https://drive.google.com/uc?export=download&id=1dC1HPPCGJ5zRUnrm1-MUCPnNS2WI4eC5', 'https://drive.google.com/uc?export=download&id=1XMgNMflu2X2iCLSTKdUEvQboBOOZq0e9'),
(18,4,16,'Diablo IV','RPG de ação isométrico contra forças infernais',249.90,'2023-06-06','18', 'https://drive.google.com/uc?export=download&id=1hirDDC3R1gFBoWkzC2cku1rQJQ63GRxj', 'https://drive.google.com/uc?export=download&id=1eO1xKi366iq3rwFy5-fvU5XB_LEemUxA'),
(19,4,14,'Crash Bandicoot 4: It\'s About Time','Plataforma 3D frenético com quebra de tempo',119.90,'2022-10-18','Livre', 'https://drive.google.com/uc?export=download&id=1S8jvSW17H4mlvC0zlCBEWhkgpzS3VTpq', 'https://drive.google.com/uc?export=download&id=1Bx5k-istYHkcVUXAD1A8q7MP7NLJ7rdV'),
(20,5,17,'Grand Theft Auto V','Mundo aberto criminal dinâmico de Los Santos',129.90,'2015-04-14','18', 'https://drive.google.com/uc?export=download&id=1u7KuEoCAW33WJf643gI7IhImqmiYk2WA', 'https://drive.google.com/uc?export=download&id=1WwLkbSotC7vWjN_5COLuqoTiu3C0kYLg'),
(21,5,17,'Red Dead Redemption 2','Épico de faroeste cinematográfico em mundo aberto',239.90,'2019-12-05','18', 'https://drive.google.com/uc?export=download&id=1XVgu-TeBTDQ9FzQDkPzSMJUAxGdUPAHe', 'https://drive.google.com/uc?export=download&id=104yFwkkUbKAntv3PucBfD5PnLMhXr7xd'),
(22,5,19,'Sid Meier\'s Civilization VI','Estratégia 4X de construção de impérios históricos',0.00,'2016-10-21','Livre', 'https://drive.google.com/uc?export=download&id=17JNdTiFzY40t3Rh5M_N_yn9iPO7oGXhv', 'https://drive.google.com/uc?export=download&id=1oU6KsV5pF39ekrRWa-ly19pxea4edeYV'),
(23,5,18,'NBA 2K24','Simulador realista de basquete de alta fidelidade',199.90,'2023-09-08','Livre', 'https://drive.google.com/uc?export=download&id=1wlARe3uiYcc7kEqQwwZlXOiB0m8cNOMB', 'https://drive.google.com/uc?export=download&id=1ZPkaEnm9NFEow7cAhwJ6qvleRSSmbwsI'),
(24,5,20,'Mafia: Definitive Edition','Remake completo de drama criminal dos anos 30',119.90,'2020-09-25','18', 'https://drive.google.com/uc?export=download&id=1lIHzC1bVpVvsbZrGZ7V9MROje8aEWGEd', 'https://drive.google.com/uc?export=download&id=1ZexxcSNXPGYhdWZgLLI4_HfTg9SxFGsw'),
(41,6,21,'Overwatch 2','Anomalia: Shooter F2P alvo de bombardeio de críticas',0.00,'2023-08-10','12', 'https://drive.google.com/uc?export=download&id=1xOR6SGCYy-rdbBf_Eu3sIfZ9vAwB4Jvr', 'https://drive.google.com/uc?export=download&id=1bmvqQ5RPnP53SgRCw4PLdNY6TdOIrv0m');

-- COMENTADO PARA NÃO SOBRESCREVER OS LINKS CUSTOMIZADOS ACIMA:
-- UPDATE Jogo 
-- SET imagem_banner = 'https://drive.google.com/uc?export=download&id=1EXGg3OZ52Uw3g59hsNV7l095RHJbfZti',
--     imagem_thumb = 'https://drive.google.com/uc?export=download&id=1kwrfS2hhS9lZMSm6vn0B-MGvMIiNQsIB';

INSERT INTO Jogo (id, publicadora, equipe_dev, titulo, descricao, preco, data_lancamento, classificacao_indicativa, imagem_banner, imagem_thumb)
SELECT 
    js.id, 
    p.nome, 
    e.nome, 
    js.titulo, 
    js.descricao, 
    js.preco, 
    js.data_lancamento, 
    js.classificacao_indicativa,
    js.imagem_banner,
    js.imagem_thumb
FROM Jogo_Staging js
JOIN Publicadora_Temp p ON js.public_fk = p.id
JOIN EquipeDev_Temp e ON js.equipe_dev_fk = e.id;

-- ============================================================================
-- 5. MATRIZ DE RELACIONAMENTO DE METADADOS (CATEGORIZAÇÃO)
-- ============================================================================

INSERT INTO Categorizacao (id, genero_fk, jogo_fk) VALUES
(1,1,1),(2,2,1),(3,3,1),(4,1,2),(5,2,2),(6,3,2),(7,5,3),(8,3,4),(9,11,4),(10,1,5),(11,12,5),
(12,1,6),(13,4,6),(14,1,7),(15,2,7),(16,11,7),(17,6,8),(18,5,9),(19,1,10),(20,2,10);

-- Como Jogo agora só tem até 25 registros, as inserções dinâmicas a seguir vão operar apenas sobre os IDs válidos:
INSERT INTO Categorizacao (id, genero_fk, jogo_fk) SELECT id+20, 1, id FROM Jogo WHERE id >= 11 AND id <= 24;
INSERT INTO Categorizacao (id, genero_fk, jogo_fk) SELECT id+120, 3, id FROM Jogo WHERE id >= 11 AND id <= 24;

-- ============================================================================
-- 6. PROCESSAMENTO DE TRANSAÇÕES FINANCEIRAS (COMPRAS)
-- ============================================================================

-- Adaptado: Compras do "Mega Hit", agora apontando para God of War (ID: 11)
INSERT INTO Compras (id, jogador_fk, jogo_fk, data_compra, valor_total, quantia, pagamento) VALUES
(1,1,11,'2025-04-01',199.90,1,'PIX'),(2,2,11,'2025-04-01',199.90,1,'CREDITO'),(3,3,11,'2025-04-01',199.90,1,'PIX'),(4,4,11,'2025-04-01',199.90,1,'BOLETO'),(5,5,11,'2025-04-01',199.90,1,'CREDITO'),
(6,6,11,'2025-04-02',199.90,1,'PIX'),(7,7,11,'2025-04-02',199.90,1,'CREDITO'),(8,8,11,'2025-04-02',199.90,1,'DEBITO'),(9,9,11,'2025-04-02',199.90,1,'PIX'),(10,10,11,'2025-04-02',199.90,1,'CREDITO'),
(11,11,11,'2025-04-03',199.90,1,'CREDITO'),(12,12,11,'2025-04-03',199.90,1,'PIX'),(13,13,11,'2025-04-03',199.90,1,'CREDITO'),(14,14,11,'2025-04-03',199.90,1,'PIX'),(15,15,11,'2025-04-03',199.90,1,'BOLETO');

-- Compras de Skull and Bones (ID: 10 - Fracasso, muitos estornos a seguir)
INSERT INTO Compras (id, jogador_fk, jogo_fk, data_compra, valor_total, quantia, pagamento) VALUES
(41,1,10,'2025-02-17',250.00,1,'PIX'),(42,2,10,'2025-02-17',250.00,1,'CREDITO'),(43,3,10,'2025-02-17',250.00,1,'CREDITO'),(44,4,10,'2025-02-17',250.00,1,'PIX'),(45,5,10,'2025-02-17',250.00,1,'DEBITO'),
(46,6,10,'2025-02-18',250.00,1,'CREDITO'),(47,7,10,'2025-02-18',250.00,1,'PIX'),(48,8,10,'2025-02-18',250.00,1,'CREDITO'),(49,9,10,'2025-02-18',250.00,1,'BOLETO'),(50,10,10,'2025-02-18',250.00,1,'CREDITO');

-- Resgates F2P de Apex Legends (ID: 5)
INSERT INTO Compras (id, jogador_fk, jogo_fk, data_compra, valor_total, quantia, pagamento) VALUES
(61,41,5,'2025-01-10',0.00,1,'GRATIS'),(62,42,5,'2025-01-10',0.00,1,'GRATIS'),(63,43,5,'2025-01-11',0.00,1,'GRATIS'),(64,44,5,'2025-01-11',0.00,1,'GRATIS'),(65,45,5,'2025-01-11',0.00,1,'GRATIS');

-- ============================================================================
-- 7. PROCESSAMENTO DE ESTORNOS E REEMBOLSOS (DEVOLUÇÃO)
-- ============================================================================

-- Estornos aplicados às compras do Skull and Bones (Compras IDs 41 a 48)
INSERT INTO Devolucao (id, compra_fk, motivo, data_solicitacao, status) VALUES
(1,41,'Jogo muito ruim, repetitivo', '2025-02-18', 'APROVADO'),
(2,42,'Problemas de conexão constantes', '2025-02-19', 'APROVADO'),
(3,43,'Não rodou bem no meu aparelho', '2025-02-19', 'APROVADO'),
(4,44,'Mecânicas frustrantes', '2025-02-20', 'APROVADO'),
(5,45,'Esperava outra coisa', '2025-02-20', 'RECUSADO'),
(6,46,'Caro demais pelo que oferece', '2025-02-21', 'APROVADO'),
(7,47,'Gráficos péssimos', '2025-02-22', 'APROVADO'),
(8,48,'Cheio de bugs', '2025-02-22', 'APROVADO');

-- ============================================================================
-- 8. CONSOLIDAÇÃO DA POSSE DE JOGOS (BIBLIOTECA)
-- ============================================================================
-- Popula a biblioteca dinamicamente a partir de compras válidas (ignorando estornos aprovados)

INSERT INTO Biblioteca (jogador_fk, jogo_fk, data_aquisicao, compra_fk) 
SELECT  
    c.jogador_fk,  
    c.jogo_fk,  
    c.data_compra,
    c.id
FROM Compras c 
LEFT JOIN Devolucao d ON c.id = d.compra_fk 
WHERE d.id IS NULL OR d.status != 'APROVADO';

-- ============================================================================
-- 9. INTERAÇÃO SOCIAL E FEEDBACK (AVALIAÇÃO)
-- ============================================================================

-- Bombardeio de críticas no Overwatch 2 (ID: 41)
INSERT INTO Avaliacao (id, jogador_fk, jogo_fk, comentario, nota, data_avaliacao) VALUES
(1,41,41,'Pior monetização já vista',1,'2023-08-11'),
(2,42,41,'Mentiram sobre o modo PvE',1,'2023-08-11'),
(3,43,41,'O jogo anterior era melhor e eles apagaram',1,'2023-08-12'),
(4,44,41,'Falso F2P, passe de batalha absurdo',1,'2023-08-12'),
(5,45,41,'Balanceamento quebrado e servidores ruins',1,'2023-08-13');

-- Amostragem de Controle do Restante do Catálogo Adaptada para os IDs válidos
INSERT INTO Avaliacao (id, jogador_fk, jogo_fk, comentario, nota, data_avaliacao) VALUES
(31,1,1,'Excelente jogo de ação espacial, campanha offline robusta e polida.',5,'2025-05-10'),
(32,1,2,'Boa física balística, mas adicionou poucas melhorias estruturais.',4,'2025-06-01'),
(33,2,6,'Mecânicas furtivas de assassinato executadas de forma primorosa.',4,'2025-05-15'),
(34,3,21,'Narrativa e fidelidade gráfica de mundo aberto sem precedentes.',5,'2025-06-15'),
(35,4,22,'Excelente jogo de estratégia, muito imersivo e desafiador.',5,'2025-06-01');

SELECT 
    id, 
    titulo, 
    publicadora, 
    equipe_dev, 
    preco, 
    data_lancamento, 
    classificacao_indicativa
FROM Jogo
ORDER BY id;

SELECT 
    id,
    nome,
    email,
    telefone,
    localizacao,
    cpf
FROM Jogador
ORDER BY id;