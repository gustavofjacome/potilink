# Modelos e Banco de Dados

O domínio está definido em `links/models.py`. O ambiente de desenvolvimento utiliza SQLite (`db.sqlite3`) e o ambiente de produção utiliza PostgreSQL via `DATABASE_URL`.

## Diagrama Entidade-Relacionamento

```mermaid
erDiagram
    AUTH_USER ||--o{ LINK : possui
    AUTH_USER {
        int id PK
        string username
        string password
    }
    LINK {
        int id PK
        string url_original
        string codigo UK
        boolean ativo
        int total_acesso
        datetime criado_em
        int usuario_id FK
    }
```

## Model `Link`

| Campo | Tipo | Restrições / Padrão | Descrição |
| --- | --- | --- | --- |
| `url_original` | `URLField` | `max_length=2048` | URL de destino |
| `codigo` | `CharField` | `max_length=30`, `unique=True` | Código aleatório (6 caracteres) ou slug personalizado |
| `ativo` | `BooleanField` | `default=True` | Controla se o redirecionamento está habilitado |
| `total_acesso` | `PositiveIntegerField` | `default=0` | Contador de redirecionamentos |
| `criado_em` | `DateTimeField` | `auto_now_add=True` | Timestamp de criação |
| `usuario` | `ForeignKey` | `AUTH_USER_MODEL`, `null=True`, `blank=True`, `on_delete=SET_NULL`, `related_name="links"` | Proprietário opcional do link |

- **Ordenação (`Meta.ordering`):** `["-criado_em"]`.
- **Política de exclusão (`SET_NULL`):** a remoção de um usuário preserva os links já emitidos sem interromper redirecionamentos existentes.

## Migrations

1. `0001_initial.py`: criação da tabela `links_link`.
2. `0002_alter_link_codigo.py`: alteração de `codigo.max_length` de `6` para `30`.
3. `0003_link_usuario.py`: adição do relacionamento opcional `usuario`.
