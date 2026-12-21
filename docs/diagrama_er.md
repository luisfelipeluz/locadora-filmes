# Diagrama ER – Locadora de Filmes (Entrega 2)

![Diagrama ER](./diagrama_er.png)

Versão em texto (Mermaid), renderizada automaticamente pelo GitHub:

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

## Relacionamentos

| Relação | Cardinalidade | Campo (FK) | `on_delete` | `related_name` |
|---|---|---|---|---|
| Gênero → Filme | 1 : N | `Filme.genero` | `PROTECT` | `filmes` |
| Cliente → Locação | 1 : N | `Locacao.cliente` | `PROTECT` | `locacoes` |
| Filme → Locação | 1 : N | `Locacao.filme` | `PROTECT` | `locacoes` |

`PROTECT` impede apagar um gênero, cliente ou filme que ainda tenha registros vinculados
(a API traduz o `ProtectedError` em `409 Conflict`).
