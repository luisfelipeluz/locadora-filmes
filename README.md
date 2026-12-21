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

<!--
TODO (Nayara): tirar os prints no DBeaver, salvar em ./imagens/ e remover as marcas de comentário abaixo.

![DBeaver - tabelas](./imagens/dbeaver_tabelas.png)
![DBeaver - diagrama ER gerado pelo DBeaver](./imagens/dbeaver_diagrama_er.png)
![DBeaver - dados da tabela de locações](./imagens/dbeaver_locacoes.png)
-->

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
| `genero` | texto | obrigatório |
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
| `DELETE` | `/api/filmes/{id}/` | Exclui um filme | `204 No Content` / `404 Not Found` |
| `GET` | `/api/filmes/resumo/` | Mostra os totais de filmes | `200 OK` |

### Exemplos de requisições e respostas

Os exemplos abaixo correspondem aos testes realizados utilizando o **Postman**.

---

#### GET — Listar filmes

Listando os filmes cadastrados.

```http
GET /api/filmes/
```

Resposta `200 OK`:

```json
[
  {
    "id": 1,
    "titulo": "Interestelar",
    "diretor": "Christopher Nolan",
    "genero": "Ficção científica",
    "duracao_min": 169,
    "classificacao": "12",
    "disponivel": true,
    "valor_diaria": "10.00",
    "data_cadastro": "2026-12-02T14:05:31.482915-03:00"
  }
]
```

![GET - Listar filmes](./imagens/get_filmes.png)

---

#### GET — Consultar filme por ID

Consultando o filme Interestelar pelo seu "id" `1`.

```http
GET /api/filmes/1/
```

Resposta `200 OK`:

```json
{
  "id": 1,
  "titulo": "Interestelar",
  "diretor": "Christopher Nolan",
  "genero": "Ficção científica",
  "duracao_min": 169,
  "classificacao": "12",
  "disponivel": true,
  "valor_diaria": "10.00",
  "data_cadastro": "2026-12-02T14:05:31.482915-03:00"
}
```

![GET - Filme por ID](./imagens/get_filme_id.png)

---

#### POST — Cadastrar filme

Adicionando o filme Avatar.

```http
POST /api/filmes/
```

```json
{
  "titulo": "Avatar",
  "diretor": "James Cameron",
  "genero": "Ficção científica",
  "duracao_min": 162,
  "classificacao": "12",
  "disponivel": true,
  "valor_diaria": 12.00
}
```

Resposta `201 Created`:

```json
{
  "id": 7,
  "titulo": "Avatar",
  "diretor": "James Cameron",
  "genero": "Ficção científica",
  "duracao_min": 162,
  "classificacao": "12",
  "disponivel": true,
  "valor_diaria": "12.00",
  "data_cadastro": "2026-12-02T16:40:12.103377-03:00"
}
```

![POST - Cadastrar filme](./imagens/post_filme.png)

---

#### PUT — Atualizar filme

Atualizando o valor do filme Avatar de `12,00` para `15,00`.

No `PUT` todos os campos obrigatórios precisam ser enviados.

```http
PUT /api/filmes/7/
```

```json
{
  "titulo": "Avatar",
  "diretor": "James Cameron",
  "genero": "Ficção científica",
  "duracao_min": 162,
  "classificacao": "12",
  "disponivel": true,
  "valor_diaria": 15.00
}
```

Resposta `200 OK`:

```json
{
  "id": 7,
  "titulo": "Avatar",
  "diretor": "James Cameron",
  "genero": "Ficção científica",
  "duracao_min": 162,
  "classificacao": "12",
  "disponivel": true,
  "valor_diaria": "15.00",
  "data_cadastro": "2026-12-02T16:40:12.103377-03:00"
}
```

![PUT - Atualizar filme](./imagens/put_filme.png)

---

#### PATCH — Atualização parcial

Atualizando o campo "disponivel" do filme Avatar de `false` para `true`.

No `PATCH` basta enviar o campo que vai mudar.

```http
PATCH /api/filmes/7/
```

```json
{
  "disponivel": true
}
```

Resposta `200 OK`:

```json
{
  "id": 7,
  "titulo": "Avatar",
  "diretor": "James Cameron",
  "genero": "Ficção científica",
  "duracao_min": 162,
  "classificacao": "12",
  "disponivel": true,
  "valor_diaria": "15.00",
  "data_cadastro": "2026-12-02T16:40:12.103377-03:00"
}
```

![PATCH - Atualizar parcialmente](./imagens/patch_filme.png)

---

#### DELETE — Excluir filme

Excluindo o filme Avatar pelo seu ``"id"``.

```http
DELETE /api/filmes/7/
```

Resposta `204 No Content`, sem corpo.

![DELETE - Excluir filme](./imagens/delete_filme.png)

---

## Filtro por gênero

Filtrando os filmes utilizando o parâmetro `genero`:

```http
GET /api/filmes/?genero=Aventura
```

![filtro-genero](./imagens/filtro_genero.png)

---

## Filtro por disponibilidade

Filtrando os filmes utilizando o parâmetro `disponivel` (`true` ou `false`):

```http
GET /api/filmes/?disponivel=true
```

![filtro-disponivel](./imagens/filtro_disponivel.png)

---

## Resumo

Rota auxiliar que mostra quantos filmes existem, quantos estão disponíveis e quantos estão alugados.

```http
GET /api/filmes/resumo/
```

Resposta `200 OK`:

```json
{
  "total": 7,
  "disponiveis": 5,
  "alugados": 2
}
```

---

## Locação de filmes

| Verbo | Rota | Descrição | Status |
|---|---|---|---|
| `POST` | `/api/filmes/{id}/alugar/` | Realiza a locação de um filme disponível | `200 OK` / `404 Not Found` / `409 Conflict` |

A ação de locação verifica se o filme existe e se está disponível para aluguel. Após uma locação realizada com sucesso, o filme passa a ficar indisponível.

- Alugando filme com sucesso:

![Alugar-filme](./imagens/alugar_filme.png)

- Erro ao tentar alugar filme indisponível (`409 Conflict`):

![Erro-Alugar-filme](./imagens/erro_alugar.png)

---


# Tratamento de erros

A API utiliza códigos HTTP para indicar o resultado das requisições:

| Status | Significado | Exemplo |
|---|---|---|
| `200 OK` | Requisição realizada com sucesso | Consulta ou atualização |
| `201 Created` | Recurso criado com sucesso | Cadastro de filme |
| `204 No Content` | Recurso excluído com sucesso | Exclusão de filme |
| `400 Bad Request` | Dados enviados são inválidos | Duração ou valor da diária menor ou igual a zero |
| `404 Not Found` | Recurso não encontrado | ID de filme inexistente |
| `409 Conflict` | Regra de negócio violada | Alugar um filme que já está alugado |
| `405 Method Not Allowed` | Método HTTP não permitido | Utilização de verbo não suportado pela rota |

### Exemplo de erro — `400 Bad Request`

Os campos ``"duracao_min"`` e ``"valor_diaria"`` precisam ser positivos, caso contrário, resulta em erro.

```json
{
  "duracao_min": ["A duração deve ser maior que zero."],
  "valor_diaria": ["O valor da diária deve ser maior que zero."]
}
```

![Validações](./imagens/validacoes_valor_duracao.png)

---

## Desenvolvimento

Projeto desenvolvido como atividade prática de desenvolvimento de **APIs REST com Django REST Framework**, da Trilha de Back-end, do Programa Trilhas Inova Maranhão, aplicando conceitos de CRUD, serialização, validação de dados, filtros e utilização de métodos HTTP.