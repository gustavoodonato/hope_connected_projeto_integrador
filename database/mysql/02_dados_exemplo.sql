-- =====================================================================
-- Hope Connected - dados de exemplo (MySQL)
-- Script 2 de 2: rode DEPOIS do 01_criar_tabelas.sql.
--
-- Todos os usuários de exemplo têm a senha:  senha123
-- (só para desenvolvimento; nunca use isso em produção)
--
-- Os usuários e as 3 primeiras solicitações são os mesmos dos mocks do
-- back-end. Os arquivos 3D das solicitações de exemplo NÃO existem em
-- disco: só a solicitação nova, criada pelo site, guarda um arquivo real.
-- Os valores de id_impressora (1, 2 e 3) são os ids das impressoras
-- criadas no script do MongoDB (hope_connected_nosql.js).
-- =====================================================================

SET NAMES utf8mb4;
USE hope_connected;

-- Usuários -------------------------------------------------------------
INSERT INTO usuarios
  (id, nome, email, senha_hash, phone, role,
   cep, logradouro, numero, complemento, bairro, cidade, estado)
VALUES
  (123, 'Murilo', 'muriloso123@gmail.com', 'scrypt:32768:8:1$maByqK7rvtOSFjeU$d42bbf9e7020ffff5e38f7e4f4975a9d1662b1de63c0f448867c9d6504c948da3b68fe805b30a679053c3341a44c8e47500735f5d7592adc0fcdd6634ef9e5e5',
   NULL, 'AACD',
   NULL, NULL, NULL, NULL, NULL, NULL, NULL),
  (456, 'Lucas', 'luquinhas24@gmail.com', 'scrypt:32768:8:1$maByqK7rvtOSFjeU$d42bbf9e7020ffff5e38f7e4f4975a9d1662b1de63c0f448867c9d6504c948da3b68fe805b30a679053c3341a44c8e47500735f5d7592adc0fcdd6634ef9e5e5',
   '55444446666', 'Fornecedor',
   '00111222', 'Rua catapimbas da silva', '323', NULL, 'Vila Assunção', 'São Caetano do Sul', 'SP'),
  (789, 'Julio', 'juliao323@gmail.com', 'scrypt:32768:8:1$maByqK7rvtOSFjeU$d42bbf9e7020ffff5e38f7e4f4975a9d1662b1de63c0f448867c9d6504c948da3b68fe805b30a679053c3341a44c8e47500735f5d7592adc0fcdd6634ef9e5e5',
   '22333334444', 'Fornecedor',
   '00111222', 'Rua belterra', '291', NULL, 'Santo amaro', 'São Paulo', 'SP');

-- Solicitações (todas pedidas pelo usuário AACD 123) --------------------
INSERT INTO solicitacoes
  (id, id_usuario_solicitante, id_usuario_destinatario, nome_peca, material_requerido,
   quantidade, prioridade, descricao,
   arquivo_nome_original, arquivo_chave, arquivo_extensao, arquivo_tamanho_bytes,
   status, data_criacao)
VALUES
  (1, 123, NULL, 'Prótese de mão', 'PLA', 2, 'Alta', NULL,
   'protese_mao.stl', 'solicitacoes/123/aaaa0001.stl', '.stl', 2048,
   'Aberto', '2026-11-10 09:00:00'),
  (2, 123, 456, 'Órtese de punho', 'PETG', 1, 'Média', NULL,
   'ortese_punho.3mf', 'solicitacoes/123/aaaa0002.3mf', '.3mf', 4096,
   'Em Produção', '2026-11-11 14:30:00'),
  (3, 123, NULL, 'Suporte de dedo', 'PLA', 5, 'Baixa', NULL,
   'suporte_dedo.obj', 'solicitacoes/123/aaaa0003.obj', '.obj', 1024,
   'Aberto', '2026-11-12 10:15:00'),
  (4, 123, 789, 'Órtese de tornozelo', 'TPU', 1, 'Alta', 'Tamanho 38, ajuste justo.',
   'ortese_tornozelo.stl', 'solicitacoes/123/aaaa0004.stl', '.stl', 8192,
   'Concluído', '2026-11-05 08:00:00');

-- Atendimentos (impressora que produz + cópia das especificações) -------
INSERT INTO atendimentos_solicitacao
  (id, id_solicitacao, id_usuario_fornecedor, id_impressora,
   marca_modelo, tecnologia, material_impressao, volume_x_mm, volume_y_mm, volume_z_mm,
   data_aceite, status_producao)
VALUES
  (1, 2, 456, 2,
   'Anycubic Photon Mono X', 'SLA', 'Resina', 192, 120, 245,
   '2026-11-11 16:00:00', 'Imprimindo'),
  (2, 4, 789, 3,
   'Bambu Lab P1S', 'FDM', 'PLA', 256, 256, 256,
   '2026-11-06 09:30:00', 'Entregue');

-- Envios ---------------------------------------------------------------
INSERT INTO envios_entregas
  (id, id_atendimento, metodo_envio, codigo_rastreio, data_envio)
VALUES
  (1, 2, 'Correios', 'BR123456789BR', '2026-11-08 11:00:00');

-- Confere quantos registros entraram ---------------------------------
SELECT 'usuarios' AS tabela, COUNT(*) AS total FROM usuarios
UNION ALL SELECT 'solicitacoes', COUNT(*) FROM solicitacoes
UNION ALL SELECT 'atendimentos_solicitacao', COUNT(*) FROM atendimentos_solicitacao
UNION ALL SELECT 'envios_entregas', COUNT(*) FROM envios_entregas;
