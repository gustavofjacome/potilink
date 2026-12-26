# Operação e Deploy (Render)

## Execução local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Por padrão, `manage.py` carrega `potilink.settings.development` (SQLite, `DEBUG=True`).

## Documentação (MkDocs)

```bash
pip install -r requirements-dev.txt
mkdocs serve -a 127.0.0.1:8001
```

Build estático:

```bash
mkdocs build --strict
```

## Deploy no Render (Blueprint)

O repositório contém os artefatos necessários para provisionamento automático via Render Blueprint:

- `render.yaml`: provisiona o banco PostgreSQL (`potilinkdb`) e o serviço web Python (`potilink`).
- `build.sh`: instala dependências de `requirements.txt`, executa `collectstatic` e aplica as migrations usando `potilink.settings.production`.
- `potilink/settings/production.py`: configura `DATABASE_URL` via `dj-database-url`, estáticos comprimidos com WhiteNoise (`CompressedManifestStaticFilesStorage`), cabeçalhos de segurança HTTPS, `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` a partir de `RENDER_EXTERNAL_HOSTNAME`.

### Variáveis de ambiente em produção

| Variável | Origem no Render | Descrição |
| --- | --- | --- |
| `DJANGO_SETTINGS_MODULE` | `render.yaml` | `potilink.settings.production` |
| `SECRET_KEY` | `generateValue: true` | Chave secreta da aplicação |
| `DEBUG` | `render.yaml` | `False` |
| `DATABASE_URL` | `fromDatabase` (`potilinkdb`) | String de conexão PostgreSQL |
| `RENDER_EXTERNAL_HOSTNAME` | Automática (Render) | Domínio público usado em `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` |
| `WEB_CONCURRENCY` | `render.yaml` | Número de workers Gunicorn/Uvicorn (`4`) |
| `ADMIN_PASSWORD` | Opcional (manual) | Se definida, cria automaticamente o superusuário `admin` durante o `build.sh` |

## Teste local de páginas `404` e `403`

```bash
DEBUG=False python manage.py runserver --insecure
```
