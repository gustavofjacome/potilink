# Potilink

Encurtador de URLs desenvolvido em Python e Django com códigos Base62, slugs personalizados, privacidade por sessão, autenticação, painel de estatísticas, tema claro/escuro e geração de QR Code em SVG.

## Funcionalidades

- Encurtamento anônimo com isolamento por sessão do navegador.
- Código personalizado opcional com bloqueio de rotas reservadas e validação contra loop no próprio domínio.
- Contas de usuário com vinculação automática dos links criados previamente na sessão.
- Painel (`/painel/`) com total de links, total de cliques, links ativos/inativos e link mais clicado.
- Ativação, desativação e exclusão de links com controle de posse (`404` / `403`).
- Geração e download de QR Code em SVG (`segno`).
- Alternância entre modo claro e modo escuro persistida em `localStorage`.
- Deploy pronto via Render Blueprint (`render.yaml` + `build.sh`).

## Execução local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Aplicação disponível em `http://127.0.0.1:8000/`.

## Documentação técnica

```bash
pip install -r requirements-dev.txt
mkdocs serve -a 127.0.0.1:8001
```

Documentação disponível em `http://127.0.0.1:8001/`.
