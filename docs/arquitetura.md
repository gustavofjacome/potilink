# Arquitetura

O projeto segue o padrão MVT do Django acrescido de uma camada de serviços (`links/services/`) desacoplada de objetos HTTP e mixins reutilizáveis (`links/mixins.py`). As configurações são separadas por ambiente em `potilink/settings/`.

## Estrutura de diretórios

```text
potilink/
├── build.sh                        # Script de build para deploy no Render
├── manage.py
├── mkdocs.yml
├── render.yaml                     # Blueprint de infraestrutura do Render
├── requirements.txt                # Dependências da aplicação e produção
├── requirements-dev.txt            # Dependências de documentação
├── docs/                           # Documentação técnica (MkDocs)
├── potilink/
│   ├── asgi.py
│   ├── urls.py
│   ├── wsgi.py
│   └── settings/
│       ├── __init__.py
│       ├── base.py                 # Configurações comuns
│       ├── development.py          # Ambiente local (SQLite, DEBUG=True)
│       └── production.py           # Ambiente Render (PostgreSQL, WhiteNoise, HTTPS)
├── links/
│   ├── forms.py                    # LinkForm (validação de URL, slug e anti-loop)
│   ├── mixins.py                   # LinkServiceMixin e LinkGerenciavelMixin
│   ├── models.py                   # Model Link
│   ├── urls.py                     # Rotas do app
│   ├── services/
│   │   ├── __init__.py
│   │   ├── analytics_service.py    # Agregação de métricas
│   │   ├── constants.py            # ALFABETO_BASE62 e CODIGOS_RESERVADOS
│   │   ├── link_service.py         # Fachada LinkServices
│   │   └── qrcode_service.py       # Geração de SVG em memória
│   ├── views/
│   │   ├── __init__.py
│   │   ├── auth.py                 # EntrarView, CadastroView, SairView
│   │   ├── links.py                # HomeView, RedirecionarLinkView, ações e QR
│   │   └── painel.py               # PainelView (ListView)
│   └── static/links/
│       ├── css/                    # main, tokens, layout, components, landing, pages
│       ├── js/                     # app.js
│       └── icons/                  # Assets SVG externos
└── templates/
    ├── base.html
    ├── 403.html
    ├── 404.html
    ├── auth/                       # entrar.html, cadastro.html
    ├── links/                      # home.html, painel.html
    └── partials/                   # shortener_form, link_card, home_sections, qr_modal
```

## Fluxo de requisição

```mermaid
flowchart LR
    C[Cliente] --> URL[urls.py]
    URL --> M[Mixins]
    M --> V[Views]
    V --> F[LinkForm]
    V --> S[LinkServices]
    S --> DB[(Banco de dados)]
    V --> T[Templates]
    T --> C
```

## Separação de responsabilidades

- **Services (`links/services/`):** operam exclusivamente com tipos Python e ORM, sem dependência de `HttpRequest` ou `request.session`.
- **Mixins (`links/mixins.py`):** concentram injeção de `LinkServices`, leitura/escrita da sessão e verificação de propriedade (`404`/`403`).
- **Views (`links/views/`):** utilizam Generic CBVs (`FormView`, `RedirectView`, `ListView`, `CreateView`, `LoginView`, `LogoutView`) com padrão Post/Redirect/Get (PRG).
- **Templates e estáticos:** herança a partir de `templates/base.html`, parciais reutilizáveis, CSS modular e ícones SVG em arquivos externos.
