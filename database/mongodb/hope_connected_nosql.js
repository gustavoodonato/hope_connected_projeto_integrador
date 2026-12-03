// =====================================================================
// Hope Connected - banco não relacional (MongoDB)
// Banco: hope_connected_nosql
//
// Coleções:
//   impressoras_3d     -> as impressoras cadastradas pelos fornecedores
//   detalhes_impressao -> configurações de fatiamento (impressão) de cada
//                         solicitação. O arquivo 3D em si NÃO fica aqui:
//                         ele fica em disco e seus dados ficam no MySQL.
//   contadores         -> guarda o último número usado como id das
//                         impressoras (o back-end usa esse contador)
//
// Como rodar:
//   - mongosh:  mongosh --file hope_connected_nosql.js
//   - Compass:  conecte em mongodb://localhost:27017, abra o "MONGOSH"
//               (parte de baixo da tela), cole o script inteiro e aperte Enter.
//
// ATENÇÃO: o script APAGA as coleções e cria tudo de novo.
// =====================================================================

db = db.getSiblingDB("hope_connected_nosql");

db.impressoras_3d.drop();
db.detalhes_impressao.drop();
db.contadores.drop();

// ---------------------------------------------------------------------
// 1. impressoras_3d
//    _id                   = número da impressora (o mesmo "id" do back-end)
//    id_usuario_fornecedor = id do fornecedor na tabela usuarios (MySQL)
//    volume_impressao      = tamanho máximo de impressão, em milímetros
// ---------------------------------------------------------------------
db.impressoras_3d.insertMany([
  {
    _id: 1,
    id_usuario_fornecedor: 456,
    marca_modelo: "Creality Ender 3 V2",
    tecnologia: "FDM",
    volume_impressao: { x_mm: 220, y_mm: 220, z_mm: 250 },
    material_impressao: "PLA",
    status_disponibilidade: "Disponível"
  },
  {
    _id: 2,
    id_usuario_fornecedor: 456,
    marca_modelo: "Anycubic Photon Mono X",
    tecnologia: "SLA",
    volume_impressao: { x_mm: 192, y_mm: 120, z_mm: 245 },
    material_impressao: "Resina",
    status_disponibilidade: "Em Uso"
  },
  {
    _id: 3,
    id_usuario_fornecedor: 789,
    marca_modelo: "Bambu Lab P1S",
    tecnologia: "FDM",
    volume_impressao: { x_mm: 256, y_mm: 256, z_mm: 256 },
    material_impressao: "PLA",
    status_disponibilidade: "Disponível"
  }
]);

// O contador começa no último id usado (3): a próxima impressora será a 4.
db.contadores.insertOne({ _id: "impressoras_3d", seq: 3 });

// ---------------------------------------------------------------------
// 2. detalhes_impressao
//    id_solicitacao = id da solicitação na tabela solicitacoes (MySQL)
// ---------------------------------------------------------------------
db.detalhes_impressao.insertMany([
  {
    id_solicitacao: 1,
    altura_camada_mm: 0.2,
    densidade_preenchimento_pct: 40,
    temperatura_bico_celsius: 210,
    suportes_necessarios: true
  },
  {
    id_solicitacao: 2,
    altura_camada_mm: 0.16,
    densidade_preenchimento_pct: 30,
    temperatura_bico_celsius: 235,
    suportes_necessarios: false
  },
  {
    id_solicitacao: 3,
    altura_camada_mm: 0.28,
    densidade_preenchimento_pct: 20,
    temperatura_bico_celsius: 205,
    suportes_necessarios: false
  },
  {
    id_solicitacao: 4,
    altura_camada_mm: 0.2,
    densidade_preenchimento_pct: 25,
    temperatura_bico_celsius: 230,
    suportes_necessarios: true
  }
]);

// Cada solicitação tem no máximo um documento de detalhes
db.detalhes_impressao.createIndex({ id_solicitacao: 1 }, { unique: true });
db.impressoras_3d.createIndex({ id_usuario_fornecedor: 1 });

// ---------------------------------------------------------------------
// Conferência
// ---------------------------------------------------------------------
print("Banco: " + db.getName());
print("impressoras_3d:     " + db.impressoras_3d.countDocuments({}) + " documentos");
print("detalhes_impressao: " + db.detalhes_impressao.countDocuments({}) + " documentos");
print("contadores:         " + db.contadores.countDocuments({}) + " documento");

// ---------------------------------------------------------------------
// EXEMPLOS DE CONSULTA (copie e cole um por vez no mongosh/Compass)
// ---------------------------------------------------------------------
// Todas as impressoras:
//   db.impressoras_3d.find()
//
// Só as disponíveis:
//   db.impressoras_3d.find({ status_disponibilidade: "Disponível" })
//
// Impressoras de um fornecedor (id do MySQL):
//   db.impressoras_3d.find({ id_usuario_fornecedor: 456 })
//
// Uma impressora pelo número:
//   db.impressoras_3d.findOne({ _id: 1 })
//
// Detalhes de impressão da solicitação 1:
//   db.detalhes_impressao.findOne({ id_solicitacao: 1 })
//
// Mudar o status de uma impressora:
//   db.impressoras_3d.updateOne(
//     { _id: 2 },
//     { $set: { status_disponibilidade: "Disponível" } }
//   )
