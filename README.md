#  API REST de Locação de Filmes

##  Integrantes do Grupo 05

- **Christian**
- **Luís Felipe**
- **Nayara**
- **Rômulo Mendes Rodrigues**
- **João Vitor Araujo Serra**

### Divisão da equipe na Entrega 2

| Integrante | Papel | Responsabilidades |
|---|---|---|
| **Luís Felipe** | Líder / Integrador | `docker-compose.yml`, `.env.example`, configuração do MySQL no `settings.py`, `requirements.txt`, revisão e merge dos PRs, envio da entrega |
| **Christian** | Modelagem | Models das 3 novas entidades, relacionamentos com `on_delete` e `related_name`, migrations, admin e diagrama ER |
| **Rômulo** | API | Serializers, viewsets e rotas das 3 entidades, chave estrangeira e filtro pela relação em filmes, erro `409` ao apagar registro em uso |
| **Vitor** | Qualidade | Testes das rotas da Entrega 1 e das novas, conferência dos status codes, `makemigrations --check` e teste em clone limpo |
| **Nayara** | Documentação | README com passo a passo, diagrama ER, tabela das entidades, endpoints com exemplos de JSON e prints do DBeaver |

---

## Descrição do problema

O projeto consiste no desenvolvimento de uma API REST para gerenciamento de filmes disponíveis para locação. A API permite cadastrar, consultar, atualizar e excluir filmes, além de realizar filtros por gênero e validar os dados enviados pelo usuário.

A aplicação foi desenvolvida utilizando **Django** e **Django REST Framework (DRF)**, com banco de dados **MySQL 8.0** executando em **Docker**.

### Entrega 2

Além do cadastro de filmes, a API agora possui **3 novas entidades relacionadas**:

- **Gênero**: classifica os filmes (um gênero possui vários filmes);
- **Cliente**: pessoa que aluga filmes;
- **Locação**: registra qual cliente alugou qual filme, por quantos dias, o valor total e a devolução.

### Modelo de dados

```mermaid
erDiagram
    GENERO  ||--o{ FILME   : "classifica"
    CLIENTE ||--o{ LOCACAO : "realiza"
    FILME   ||--o{ LOCACAO : "é alugado em"

    GENERO {
        int id PK
        string nome UK
        text descricao
        bool ativo
        datetime criado_em
    }
    FILME {
        int id PK
        string titulo
        string diretor
        int genero_id FK
        int duracao_min
        string classificacao
        bool disponivel
        decimal valor_diaria
        datetime data_cadastro
    }
    CLIENTE {
        int id PK
        string nome
        string cpf UK
        string telefone
        string email
        datetime data_cadastro
    }
    LOCACAO {
        int id PK
        int filme_id FK
        int cliente_id FK
        datetime data_locacao
        date data_prevista_devolucao
        date data_devolucao
        decimal valor_total
        string status
    }
```

> As chaves estrangeiras usam `PROTECT`: não é possível excluir um gênero, cliente ou filme que esteja vinculado a outros registros (a API responde `409 Conflict`).

O diagrama também está disponível como imagem em [`docs/diagrama_er.png`](./docs/diagrama_er.png) (detalhes em [`docs/diagrama_er.md`](./docs/diagrama_er.md)).

### Tabela das entidades

| Entidade | Tabela no MySQL | Campos | Relacionamentos |
|---|---|---|---|
| **Gênero** | `filmes_genero` | `id`, `nome` (único), `descricao`, `ativo`, `criado_em` | 1 gênero → N filmes (`related_name="filmes"`) |
| **Filme** | `filmes_filme` | `id`, `titulo`, `diretor`, `genero` (FK), `duracao_min`, `classificacao`, `disponivel`, `valor_diaria`, `data_cadastro` | N filmes → 1 gênero (`PROTECT`); 1 filme → N locações (`related_name="locacoes"`) |
| **Cliente** | `clientes_cliente` | `id`, `nome`, `cpf` (único), `telefone`, `email`, `data_cadastro` | 1 cliente → N locações (`related_name="locacoes"`) |
| **Locação** | `locacoes_locacao` | `id`, `cliente` (FK), `filme` (FK), `data_locacao`, `data_prevista_devolucao`, `data_devolucao`, `valor_total`, `status` | N locações → 1 cliente e 1 filme (ambos `PROTECT`) |

---

## Como instalar e rodar

### Pré-requisitos

- [Python 3.10+](https://www.python.org/downloads/)
- [Docker](https://docs.docker.com/get-docker/) com Docker Compose
- Apenas no **Linux**, as bibliotecas de compilação do driver MySQL:

```bash
sudo apt install libmysqlclient-dev pkg-config build-essential python3-dev
```

### 1. Clonar o repositório

```bash
git clone <URL_DO_REPOSITORIO>
```

### 2. Entrar na pasta do projeto

```bash
cd <NOME_DO_PROJETO>
```

### 3. Configurar as variáveis de ambiente

```bash
cp .env.example .env        # Linux/macOS
copy .env.example .env      # Windows
```

Abra o `.env` e **troque as senhas** (`DB_PASSWORD` e `DB_ROOT_PASSWORD`). O mesmo
arquivo é lido pelo Docker Compose e pelo Django, então os dois usam sempre os mesmos valores.

> Se a porta `3306` já estiver ocupada na sua máquina, mude `DB_PORT` (por exemplo `DB_PORT=3309`).

### 4. Subir o banco de dados MySQL 8.0 (Docker)

```bash
docker compose up -d
```

Aguarde o container ficar saudável (`docker compose ps` deve mostrar `healthy`).

### 5. Criar o ambiente virtual

```bash
python -m venv venv
```

### 6. Ativar o ambiente virtual

**Windows:**

```bash
venv\Scripts\activate
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

### 7. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 8. Executar as migrações

```bash
python manage.py migrate
```

> As migrações já estão versionadas no repositório; **não** é preciso rodar `makemigrations`.

### 9. Criar o superusuário

```bash
python manage.py createsuperuser
```

Preencha as informações solicitadas no terminal, como nome de usuário, e-mail e senha.

### 10. Iniciar o servidor

```bash
python manage.py runserver
```

A API estará disponível em:

```text
http://127.0.0.1:8000/api/
```

### Executar os testes automatizados

Com o banco do Docker rodando:

```bash
python manage.py test
```

### Conferindo o banco no DBeaver

Com o container do MySQL rodando (`docker compose up -d`) e as migrações aplicadas, é possível visualizar as tabelas no [DBeaver](https://dbeaver.io/download/):

1. **Database → New Database Connection → MySQL**;
2. Preencha a conexão com os valores do `.env` (padrão):

| Campo | Valor |
|---|---|
| Server Host | `DB_HOST` do `.env` (padrão `127.0.0.1`) |
| Port | `DB_PORT` do `.env` (padrão `3306`) |
| Database | `DB_NAME` do `.env` (padrão `locadora`) |
| Username | `DB_USER` do `.env` (padrão `locadora`) |
| Password | `DB_PASSWORD` do `.env` |

3. Na aba **Driver properties**, defina `allowPublicKeyRetrieval` como `true` (necessário no MySQL 8 caso o DBeaver exiba o erro *Public Key Retrieval is not allowed*);
4. Clique em **Test Connection** e depois em **Finish**;
5. Abra `locadora → Tables`: devem aparecer `filmes_genero`, `filmes_filme`, `clientes_cliente`, `locacoes_locacao` e as tabelas internas do Django.

As tabelas das quatro entidades, junto das tabelas internas do Django:

![DBeaver - tabelas](./imagens/dbeaver_tabelas.png)

O diagrama gerado pelo próprio DBeaver (**View Diagram**), a partir das chaves
estrangeiras que existem no banco. As três ligações aparecem ali:
`filmes_genero → filmes_filme`, `clientes_cliente → locacoes_locacao` e
`filmes_filme → locacoes_locacao`:

![DBeaver - diagrama ER gerado pelo DBeaver](./imagens/dbeaver_diagrama_er.png)

Os dados da tabela de locações, com as colunas `cliente_id` e `filme_id` marcadas
como chave estrangeira, os três valores possíveis de `status` e o `data_devolucao`
preenchido apenas nas locações já encerradas:

![DBeaver - dados da tabela de locações](./imagens/dbeaver_locacoes.png)

> Nos prints a porta aparece como `3309` porque a `3306` já estava ocupada na máquina
> usada para a captura. É só o valor de `DB_PORT` no `.env`; o padrão do projeto segue
> sendo a `3306`.

### Observações

- Usamos o **Django 5.2 LTS** porque o Django 6.x exige MySQL 8.4 ou superior, e o projeto utiliza o **MySQL 8.0**.
- Para parar o banco: `docker compose down` (os dados são mantidos). Para apagar também os dados: `docker compose down -v`.

---

# Campos do filme

| Campo | Tipo | Observação |
|---|---|---|
| `id` | inteiro | gerado automaticamente |
| `titulo` | texto | obrigatório |
| `diretor` | texto | obrigatório |
| `genero` | inteiro (FK) | obrigatório: `id` de um gênero cadastrado |
| `genero_nome` | texto | somente leitura: nome do gênero |
| `duracao_min` | inteiro | deve ser maior que zero |
| `classificacao` | texto | `livre`, `12`, `14`, `16` ou `18` |
| `disponivel` | booleano | começa como `true` |
| `valor_diaria` | decimal | deve ser maior que zero |
| `data_cadastro` | data e hora | preenchida automaticamente |

---

# Endpoints

## Filmes

| Verbo | Rota | Descrição | Status |
|---|---|---|---|
| `GET` | `/api/filmes/` | Lista todos os filmes cadastrados | `200 OK` |
| `GET` | `/api/filmes/{id}/` | Consulta um filme pelo ID | `200 OK` / `404 Not Found` |
| `POST` | `/api/filmes/` | Cadastra um novo filme | `201 Created` / `400 Bad Request` |
| `PUT` | `/api/filmes/{id}/` | Atualiza um filme existente | `200 OK` / `400 Bad Request` / `404 Not Found` |
| `PATCH` | `/api/filmes/{id}/` | Atualiza parcialmente um filme | `200 OK` / `400 Bad Request` / `404 Not Found` |
| `DELETE` | `/api/filmes/{id}/` | Exclui um filme | `204 No Content` / `404 Not Found` / `409 Conflict` |

> ⚠️ **Mudança na Entrega 2:** o campo `genero` do filme agora é o **`id` de um gênero cadastrado** (antes era texto livre). A resposta traz também `genero_nome`, somente leitura. Os filmes que já existiam foram migrados automaticamente para a nova tabela de gêneros.

Exemplo de corpo para `POST /api/filmes/`:

```json
{
  "titulo": "Avatar",
  "diretor": "James Cameron",
  "genero": 1,
  "duracao_min": 162,
  "classificacao": "12",
  "disponivel": true,
  "valor_diaria": "12.00"
}
```

### Exemplos de requisições e respostas

Os exemplos abaixo correspondem aos testes realizados utilizando o **Postman**.

---

#### GET — Listar filmes

Listando os filmes cadastrados.

![GET - Listar filmes](./imagens/get_filmes.png)

---

#### GET — Consultar filme por ID

Consultando o filme Interestelar pelo seu "id" `1`.

![GET - Filme por ID](./imagens/get_filme_id.png)

---

#### POST — Cadastrar filme

Adicionando o filme Avatar.

![POST - Cadastrar filme](./imagens/post_filme.png)

---

#### PUT — Atualizar filme

Atualizando o valor do filme Avatar de `12,00` para `15,00`.

![PUT - Atualizar filme](./imagens/put_filme.png)

---

#### PATCH — Atualização parcial

Atualizando o campo "diponível" do filme Avatar de `false` para `true`.

![PATCH - Atualizar parcialmente](./imagens/patch_filme.png)

---

#### DELETE — Excluir filme

Excluindo o filme Avatar pelo seu ``"id"``.

![DELETE - Excluir filme](./imagens/delete_filme.png)

---

##  Filtro por gênero

Filtrando os filmes pelo gênero relacionado. O parâmetro `genero` aceita as duas formas:

- pelo **id**: `/api/filmes/?genero=1` (também disponível como `/api/filmes/?genero_id=1`);
- pelo **nome**, como na Entrega 1: `/api/filmes/?genero=Ação` (sem diferenciar maiúsculas de minúsculas).


![filtro-genero](./imagens/filtro_genero.png)

---

## Filtro por disponibilidade

Filtrando os filmes utilizando o parâmetro `disponivel` (aceita `true`/`false` ou `1`/`0`; qualquer outro valor retorna `400 Bad Request`):

![filtro-disponivel](./imagens/filtro_disponivel.png)

---

## Resumo

Rota auxiliar que mostra quantos filmes existem, quantos estão disponíveis, quantos
estão alugados e quantos filmes cada gênero tem (consulta agregada com `annotate` e `Count`).

```http
GET /api/filmes/resumo/
```

Resposta `200 OK`:

```json
{
  "total": 7,
  "disponiveis": 5,
  "alugados": 2,
  "por_genero": [
    { "id": 1, "nome": "Ação", "total_filmes": 4 },
    { "id": 2, "nome": "Ficção Científica", "total_filmes": 3 }
  ]
}
```

---

## Gêneros

| Verbo | Rota | Descrição | Status |
|---|---|---|---|
| `GET` | `/api/generos/` | Lista todos os gêneros | `200 OK` |
| `GET` | `/api/generos/{id}/` | Consulta um gênero | `200 OK` / `404 Not Found` |
| `POST` | `/api/generos/` | Cadastra um gênero | `201 Created` / `400 Bad Request` |
| `PUT` | `/api/generos/{id}/` | Atualiza um gênero | `200 OK` / `400 Bad Request` / `404 Not Found` |
| `PATCH` | `/api/generos/{id}/` | Atualiza parcialmente um gênero | `200 OK` / `400 Bad Request` / `404 Not Found` |
| `DELETE` | `/api/generos/{id}/` | Exclui um gênero | `204 No Content` / `404 Not Found` / `409 Conflict` |

Regras:

- `nome` (até 50 caracteres) é obrigatório e **único**, sem diferenciar maiúsculas de minúsculas; `descricao` é obrigatória;
- `ativo` é opcional e vale `true` por padrão; `criado_em` é preenchido automaticamente;
- não é possível cadastrar (ou mudar) um filme para um gênero **inativo** (`400 Bad Request`); filmes que já estavam nele podem continuar sendo editados;
- um gênero que possui filmes **não pode ser excluído** (`409 Conflict`).

```json
{
  "nome": "Ficção Científica",
  "descricao": "Filmes sobre ciência e futuro",
  "ativo": true
}
```

---

## Clientes

| Verbo | Rota | Descrição | Status |
|---|---|---|---|
| `GET` | `/api/clientes/` | Lista todos os clientes | `200 OK` |
| `GET` | `/api/clientes/{id}/` | Consulta um cliente | `200 OK` / `404 Not Found` |
| `POST` | `/api/clientes/` | Cadastra um cliente | `201 Created` / `400 Bad Request` |
| `PUT` | `/api/clientes/{id}/` | Atualiza um cliente | `200 OK` / `400 Bad Request` / `404 Not Found` |
| `PATCH` | `/api/clientes/{id}/` | Atualiza parcialmente um cliente | `200 OK` / `400 Bad Request` / `404 Not Found` |
| `DELETE` | `/api/clientes/{id}/` | Exclui um cliente | `204 No Content` / `404 Not Found` / `409 Conflict` |

Regras:

- todos os campos são obrigatórios: `nome` (até 120 caracteres), `cpf`, `telefone` (até 15 caracteres) e `email` (formato válido);
- o `cpf` é **único** e deve ter exatamente **11 dígitos numéricos** (sem pontos ou traço);
- `data_cadastro` é preenchido automaticamente (somente leitura);
- um cliente que possui locações **não pode ser excluído** (`409 Conflict`).

```json
{
  "nome": "Maria Silva",
  "cpf": "12345678901",
  "telefone": "98999990000",
  "email": "maria@email.com"
}
```

---

## Locações

| Verbo | Rota | Descrição | Status |
|---|---|---|---|
| `GET` | `/api/locacoes/` | Lista as locações (aceita filtros) | `200 OK` / `400 Bad Request` |
| `GET` | `/api/locacoes/{id}/` | Consulta uma locação | `200 OK` / `404 Not Found` |
| `POST` | `/api/locacoes/` | Aluga um filme para um cliente | `201 Created` / `400 Bad Request` / `409 Conflict` |
| `POST` | `/api/locacoes/{id}/devolver/` | Registra a devolução do filme | `200 OK` / `404 Not Found` / `409 Conflict` |
| `DELETE` | `/api/locacoes/{id}/` | Exclui uma locação **já devolvida** | `204 No Content` / `404 Not Found` / `409 Conflict` |
| `POST` | `/api/filmes/{id}/alugar/` | Atalho: aluga o filme da rota (informar `cliente` e `data_prevista_devolucao`) | `201 Created` / `400 Bad Request` / `404 Not Found` / `409 Conflict` |

Filtros da listagem: `?status=aberta`, `?status=devolvida` ou `?status=atrasada`, além de `?cliente={id}` e `?filme={id}` (podem ser combinados).

**Criar uma locação** (campos obrigatórios; `data_prevista_devolucao` no formato `AAAA-MM-DD`):

```json
{
  "cliente": 1,
  "filme": 2,
  "data_prevista_devolucao": "2026-12-22"
}
```

Resposta `201 Created` (criada em 19/12/2026, diária de R$ 12,00):

```json
{
  "id": 1,
  "cliente": 1,
  "cliente_nome": "Maria Silva",
  "filme": 2,
  "filme_titulo": "Avatar",
  "data_locacao": "2026-12-19T10:30:00-03:00",
  "data_prevista_devolucao": "2026-12-22",
  "data_devolucao": null,
  "valor_total": "36.00",
  "status": "aberta"
}
```

Regras de negócio:

- `valor_total`, `data_locacao`, `data_devolucao` e `status` são calculados pela API (valores enviados no corpo são ignorados);
- `valor_total` = `valor_diaria` do filme × dias entre hoje e `data_prevista_devolucao` (mínimo de 1 diária). O valor fica gravado e **não muda** se o preço do filme mudar depois;
- `data_prevista_devolucao` não pode ser anterior a hoje nem estar a mais de 365 dias; o valor total também não pode ultrapassar o limite do campo (R$ 999.999,99);
- `status`: nasce `aberta`; vira `atrasada` quando a data prevista passa sem devolução (atualizado automaticamente a cada requisição às locações); vira `devolvida` ao devolver;
- ao alugar, o filme passa a `disponivel = false`; se já estiver alugado (inclusive por uma locação atrasada), a API responde `409 Conflict` com `{"erro": "Filme já está alugado."}` e nada é criado;
- a criação da locação e a mudança de disponibilidade acontecem na mesma transação, com bloqueio do registro do filme, evitando que dois pedidos simultâneos aluguem o mesmo filme;
- ao devolver, `data_devolucao` recebe a data de hoje, o `status` vira `devolvida` e o filme volta a ficar disponível; devolver duas vezes retorna `409 Conflict`;
- só é possível excluir locações `devolvida`s; não existe `PUT`/`PATCH` em locações (`405 Method Not Allowed`), pois trocar cliente ou filme quebraria a disponibilidade. Para encerrar use `devolver`.

> ⚠️ **Mudança na Entrega 2:** o atalho `POST /api/filmes/{id}/alugar/` agora exige `cliente` e `data_prevista_devolucao` no corpo, cria uma locação de verdade e responde `201 Created` (antes respondia `200 OK` e não recebia corpo).

- Alugando filme com sucesso (Entrega 1, sem cliente):

![Alugar-filme](./imagens/alugar_filme.png)

- Erro ao tentar alugar filme indisponível (`409 Conflict`):

![Erro-Alugar-filme](./imagens/erro_alugar.png)

---


# ❌ Tratamento de erros

A API utiliza códigos HTTP para indicar o resultado das requisições:

| Status | Significado | Exemplo |
|---|---|---|
| `200 OK` | Requisição realizada com sucesso | Consulta ou atualização |
| `201 Created` | Recurso criado com sucesso | Cadastro de filme |
| `204 No Content` | Recurso excluído com sucesso | Exclusão de filme |
| `400 Bad Request` | Dados enviados são inválidos | Duração ou valor da diária menor ou igual a zero; CPF fora do padrão; filtro com valor inválido |
| `404 Not Found` | Recurso não encontrado | ID de filme inexistente |
| `409 Conflict` | Conflito com o estado atual dos dados | Alugar filme já alugado; excluir gênero/cliente/filme que possui vínculos |
| `405 Method Not Allowed` | Método HTTP não permitido | Utilização de verbo não suportado pela rota |

### Exemplo de erro — `400 Bad Request`

Os campos ``"duração"`` e ``"valor_diaria"`` precisam ser positivos, caso contrário, resulta em erro.

![Validações](./imagens/validacoes_valor_duracao.png)

---

## Desenvolvimento

Projeto desenvolvido como atividade prática de desenvolvimento de **APIs REST com Django REST Framework**, da Trilha de Back-end, do Programa Trilhas Inova Maranhão, aplicando conceitos de CRUD, serialização, validação de dados, filtros e utilização de métodos HTTP. Na Entrega 2 foram acrescentados relacionamentos entre entidades (chaves estrangeiras), migração de dados, regras de negócio transacionais, testes automatizados e banco de dados MySQL em contêiner Docker.