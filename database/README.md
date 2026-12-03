# Bancos de dados do Hope Connected

O projeto usa **dois bancos**:

| Banco | O que guarda | Arquivo |
|---|---|---|
| **MySQL** (`hope_connected`) | usuários, solicitações, atendimentos e envios | `mysql/01_criar_tabelas.sql` e `mysql/02_dados_exemplo.sql` |
| **MongoDB** (`hope_connected_nosql`) | impressoras 3D, configurações de impressão e o contador de ids | `mongodb/hope_connected_nosql.js` |

> As impressoras ficam **só no MongoDB**. Não existe tabela de impressoras no MySQL.
> O arquivo 3D (STL etc.) fica **em disco** (pasta `ARQUIVOS_DIR` do back-end); no MySQL ficam só os dados dele (nome, extensão, tamanho e o caminho).

---

## 1. Instalar (uma vez só)

- **MySQL:** baixe o *MySQL Installer* em dev.mysql.com/downloads/installer e instale o **MySQL Server 8** e o **MySQL Workbench**. Anote a senha do usuário `root` que você escolher.
- **MongoDB:** baixe o *MongoDB Community Server* e o **MongoDB Compass** em mongodb.com/try/download/community. O Compass já tem um terminal embutido (o MONGOSH), então o `mongosh` separado é opcional.

## 2. Criar o banco MySQL

**Pelo Workbench (mais fácil):**
1. Abra o Workbench e entre na conexão local (`localhost`, usuário `root`).
2. Menu **File > Open SQL Script** e escolha `mysql/01_criar_tabelas.sql`.
3. Clique no raio ⚡ (Execute). Depois repita com `mysql/02_dados_exemplo.sql`.

**Pelo terminal:**
```
mysql -u root -p
source C:/caminho/do/projeto/database/mysql/01_criar_tabelas.sql;
source C:/caminho/do/projeto/database/mysql/02_dados_exemplo.sql;
```
Use barras normais (`/`) no caminho. No PowerShell, o símbolo `<` não funciona para isso, por isso o `source`.

**Conferir:**
```sql
USE hope_connected;
SHOW TABLES;            -- 4 tabelas
SELECT * FROM usuarios; -- 3 usuários
```

## 3. Criar o banco MongoDB

1. Confirme que o MongoDB está rodando (o instalador cria o serviço *MongoDB Server*).
2. Abra o **Compass** e conecte em `mongodb://localhost:27017`.
3. Abra o **MONGOSH** (barra na parte de baixo da tela), cole **todo** o conteúdo de `mongodb/hope_connected_nosql.js` e aperte Enter.

Ou, pelo terminal, dentro da pasta `mongodb`:
```
mongosh --file hope_connected_nosql.js
```

**Conferir:** deve aparecer o banco `hope_connected_nosql` com `impressoras_3d` (3 documentos), `detalhes_impressao` (4) e `contadores` (1). O próprio script imprime essas contagens no final. No fim do arquivo há exemplos de consultas para copiar e testar.

## 4. Ligar o back-end nos bancos (parar de usar os mocks)

O back-end escolhe de onde vêm os dados pela variável de ambiente **`STAGE`** (arquivo `back-end/src/shared/enviroments.py`):

| `STAGE` | O que as rotas usam |
|---|---|
| `TEST` (padrão, se não definir nada) | mocks: os dados ficam só na memória e somem ao reiniciar |
| `DEV` ou `PROD` | os bancos de verdade: usuários e solicitações no **MySQL**, impressoras no **MongoDB** |

Para usar os bancos:

1. Instale as dependências (dentro da pasta `back-end`):
   ```
   pip install -r requirements.txt
   ```
2. Defina as variáveis e rode o back-end.

   **Git Bash:**
   ```
   export STAGE=DEV
   export MYSQL_PASSWORD="a-senha-do-seu-mysql"
   python app.py
   ```
   **PowerShell:**
   ```
   $env:STAGE = "DEV"
   $env:MYSQL_PASSWORD = "a-senha-do-seu-mysql"
   python app.py
   ```

| Variável | Padrão | Para que serve |
|---|---|---|
| `STAGE` | `TEST` | `TEST` usa mocks; `DEV` ou `PROD` usa os bancos |
| `MYSQL_HOST` | `localhost` | endereço do MySQL |
| `MYSQL_PORT` | `3306` | porta do MySQL |
| `MYSQL_USER` | `root` | usuário do MySQL |
| `MYSQL_PASSWORD` | *(vazio)* | senha do MySQL |
| `MYSQL_DATABASE` | `hope_connected` | nome do banco MySQL |
| `MONGO_URI` | `mongodb://localhost:27017` | endereço do MongoDB |
| `MONGO_DATABASE` | `hope_connected_nosql` | nome do banco MongoDB |
| `ARQUIVOS_DIR` | `arquivos_3d` | pasta onde ficam os arquivos 3D |

As variáveis valem só para o terminal em que você as definiu. **Não coloque senha no código nem no GitHub.**

Se o `STAGE` for outro valor (por exemplo `PROD2`), o back-end avisa com um erro: só `TEST`, `DEV` e `PROD` existem. Se os bancos estiverem desligados, o erro só aparece na primeira rota que precisar deles.

## 5. Como os dois bancos se ligam

O MongoDB não confere chaves estrangeiras, então a ligação é feita pelos ids, e o **back-end** é quem precisa checar se eles existem.

| De | Para |
|---|---|
| `impressoras_3d.id_usuario_fornecedor` (Mongo) | `usuarios.id` (MySQL) |
| `detalhes_impressao.id_solicitacao` (Mongo) | `solicitacoes.id` (MySQL) |
| `atendimentos_solicitacao.id_impressora` (MySQL) | `impressoras_3d._id` (Mongo, um número) |

- O `_id` da impressora no Mongo é um **número**, igual ao `id` da entidade. O próximo número vem da coleção `contadores`, e um número apagado nunca é reaproveitado.
- Em `atendimentos_solicitacao` fica também uma **cópia das especificações** da impressora (modelo, tecnologia, material e volume) no momento em que o fornecedor aceita o pedido.
- A coluna `id_usuario_destinatario` da solicitação diz **qual fornecedor aceitou**; fica vazia (`NULL`) enquanto o pedido está aberto.

## 6. Dados de exemplo

- Usuários (mesmos ids dos mocks): `123` Murilo (AACD), `456` Lucas e `789` Julio (fornecedores).
- A senha de todos é **`senha123`** (só para desenvolvimento).
- As solicitações 2 e 4 já têm atendimento, e a 4 tem envio (Correios), para testar a cadeia completa.
- Os arquivos 3D das solicitações de exemplo **não existem em disco**, então baixar o arquivo delas dá erro. Solicitações novas, criadas pelo site, guardam o arquivo de verdade.

## 7. Testes

Na pasta `back-end`:
```
python -m pytest src/tests -q
```
Os testes dos repositórios do **MySQL** só rodam se você ligar a variável `RUN_DB_TESTS=1` (e definir `MYSQL_PASSWORD`). Eles usam um banco **separado**, o `hope_connected_test`, que é apagado e recriado a cada teste. O seu banco `hope_connected` nunca é tocado.
```
RUN_DB_TESTS=1 python -m pytest src/tests -q
```
Sem essa variável, esses testes são pulados. Os testes do repositório do MongoDB usam um banco simulado e rodam sempre.

## 8. Começar do zero

Rode os scripts de novo. **Cuidado:** o `01_criar_tabelas.sql` apaga o banco `hope_connected` e o script do Mongo apaga as coleções antes de recriar. Tudo que foi cadastrado à mão se perde.

## Observações

- Os nomes das colunas do MySQL seguem as entidades do back-end (`User`, `Solicitacao` e `Arquivo3D`).
- O volume de impressão está em **milímetros** (`x_mm`, `y_mm`, `z_mm`).
- Os repositórios reais ficam em `back-end/src/shared/infra/repositories/`: `user_repository_mysql.py`, `solicitacao_repository_mysql.py` e `impressora_repository_mongo.py`.
