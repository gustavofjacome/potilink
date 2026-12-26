# Frontend e Design System

Interface neo-brutalista implementada em HTML semântico, CSS modular e JavaScript sem etapa de build.

## Tokens (`links/static/links/css/tokens.css`)

| Variável | Modo Claro | Modo Escuro | Uso |
| --- | --- | --- | --- |
| `--background` | `oklch(97.2% 0.018 85)` | `#121520` | Fundo principal |
| `--foreground` | `oklch(21% 0.05 268)` | `#f4f1ea` | Texto principal |
| `--card` | `oklch(99.5% 0.005 85)` | `#1c2133` | Superfície de cards |
| `--secondary` | `oklch(93.5% 0.035 80)` | `#171b29` | Seções secundárias e links inativos |
| `--primary` | `oklch(72% 0.17 38)` | `#ff7a50` | Ações principais e marca |
| `--primary-strong` | `oklch(56% 0.19 35)` | `#ff9470` | Links e indicadores |
| `--highlight` | `oklch(91% 0.15 96)` | `#ffe066` | Destaque de links curtos e métricas |
| `--mint` | `oklch(88% 0.09 172)` | `#5ce0c2` | Estados ativos e confirmação de cópia |
| `--border-color` | `var(--foreground)` | `#3a425e` | Contornos estruturais (`2px`) |
| `--shadow-color` | `var(--foreground)` | `#06080e` | Sombras deslocadas |

## Tema claro e escuro

- Controlado por `data-theme="light" | "dark"` no elemento `<html>`.
- Script inline no `<head>` de `templates/base.html` aplica a preferência de `localStorage` (`potilink-theme`) ou `prefers-color-scheme` antes da primeira renderização.
- Alternância gerenciada por `links/static/links/js/app.js` com os ícones `moon.svg` e `sun.svg`.

## Tipografia

- `--font-display`: `Bricolage Grotesque` (600–800)
- `--font-sans`: `DM Sans` (400–700)
- `--font-mono`: `JetBrains Mono` (500, 700)

## Organização dos estáticos

```text
links/static/links/
├── css/
│   ├── main.css        # Importa os módulos abaixo
│   ├── tokens.css      # Variáveis, modo escuro, reset e utilitários
│   ├── layout.css      # Header, navegação, botão de tema e footer
│   ├── components.css  # Formulário, cards de link, ações e modal QR
│   ├── landing.css     # Hero, Antes/Depois, faixa, recursos, passos, FAQ e CTA
│   └── pages.css       # Autenticação, painel e páginas 404/403
├── js/
│   └── app.js          # Tema, cópia, modal QR, FAQ, confirmação e foco
└── icons/              # Logo e 14 ícones em SVG externo
```

## Templates

- `templates/base.html`: layout base compartilhado.
- `templates/links/`: `home.html` e `painel.html`.
- `templates/auth/`: `entrar.html` e `cadastro.html`.
- `templates/partials/`: `shortener_form.html`, `link_card.html`, `home_sections.html` e `qr_modal.html`.
- `templates/404.html` e `templates/403.html`: páginas de erro servidas quando `DEBUG = False`.
