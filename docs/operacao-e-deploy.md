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

## Deploy no Koyeb

O repositório inclui `.python-version`, `Procfile` e `start.sh` para deploy direto a partir do GitHub:

1. Criar um banco PostgreSQL no Koyeb (ou Neon) e copiar a `DATABASE_URL`.
2. Criar um **Web Service** conectado ao repositório `potilink` (branch `main`, Buildpack Python).
3. Definir as variáveis de ambiente:
   - `DJANGO_SETTINGS_MODULE=potilink.settings.production`
   - `SECRET_KEY=<chave-aleatoria>`
   - `DEBUG=False`
   - `DATABASE_URL=<connection-string-postgres>`
   - `ADMIN_PASSWORD=<senha-opcional>` (cria o superusuário `admin` automaticamente)
4. O domínio público é reconhecido automaticamente via `KOYEB_PUBLIC_DOMAIN`.

## Deploy no PythonAnywhere (SQLite)

1. Clonar o repositório no console Bash do PythonAnywhere e criar o ambiente virtual com Python 3.12+:

```bash
git clone https://github.com/gustavofjacome/potilink.git
cd potilink
python3.12 -m venv .venv
source .venv/bin/activate
pip install Django==6.1.4 segno==1.6.6 whitenoise>=6.8.0
python manage.py migrate --settings=potilink.settings.production
python manage.py collectstatic --noinput --settings=potilink.settings.production
```

2. Na aba **Web**, criar uma aplicação manual (Python 3.12), apontar **Virtualenv** para `/home/<usuario>/potilink/.venv` e **Static files** (`/static/` → `/home/<usuario>/potilink/staticfiles`).
3. No arquivo WSGI da aba **Web**, definir `SECRET_KEY`, `ALLOWED_HOSTS`, `DJANGO_SETTINGS_MODULE = "potilink.settings.production"` e importar `application` de `potilink.wsgi`.

## Teste local de páginas `404` e `403`

```bash
DEBUG=False python manage.py runserver --insecure
```
