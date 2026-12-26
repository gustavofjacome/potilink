# Rotas, Views e Mixins

`potilink/urls.py` expõe `admin/` e delega a raiz (`""`) para `links/urls.py`. Em `links/urls.py`, todas as rotas fixas precedem `<str:codigo>/`.

## Endpoints

| Rota | Nome | View | Classe Base | Métodos | Controle de Acesso | Respostas |
| --- | --- | --- | --- | --- | --- | --- |
| `/` | `home` | `HomeView` | `FormView` | `GET`, `POST` | Público (sessão/conta) | `200`, `302` |
| `/entrar/` | `entrar` | `EntrarView` | `LoginView` | `GET`, `POST` | Público | `200`, `302` |
| `/cadastro/` | `cadastro` | `CadastroView` | `CreateView` | `GET`, `POST` | Público | `200`, `302` |
| `/sair/` | `sair` | `SairView` | `LogoutView` | `POST` | Autenticado (CSRF) | `302` |
| `/painel/` | `painel` | `PainelView` | `ListView` | `GET` | `LoginRequiredMixin` | `200`, `302` |
| `/links/<codigo>/status/` | `alterar_status` | `AlterarStatusLinkView` | `View` | `POST` | `LinkGerenciavelMixin` | `302`, `403`, `404` |
| `/links/<codigo>/excluir/` | `excluir_link` | `ExcluirLinkView` | `View` | `POST` | `LinkGerenciavelMixin` | `302`, `403`, `404` |
| `/links/<codigo>/qrcode/` | `qrcode_link` | `QRCodeLinkView` | `View` | `GET` | `LinkGerenciavelMixin` | `200` (`image/svg+xml`), `403`, `404` |
| `/<codigo>/` | `redirecionar` | `RedirecionarLinkView` | `RedirectView` | `GET` | Público (links ativos) | `302`, `404` |

A rota `/links/<codigo>/qrcode/` aceita `?download=1` para definir `Content-Disposition: attachment; filename="potilink-<codigo>.svg"`.

## Mixins (`links/mixins.py`)

- **`LinkServiceMixin`:** expõe `self.service` (`LinkServices`) e centraliza operações sobre `SESSION_KEY = "meus_codigos"`.
- **`LinkGerenciavelMixin`:** sobrescreve `dispatch()`, resolve o `Link` pelo `codigo` (`404` se inexistente), valida posse via `pode_gerenciar_link` (`403` via `PermissionDenied` se negado) e atribui `self.link`.

## Validação (`links/forms.py`)

- `url_original`: máximo `2048` caracteres, esquemas restritos a `http` e `https` e bloqueio de encurtamento apontando para o próprio `host_atual`.
- `codigo_personalizado`: `SlugField` opcional com máximo de `30` caracteres.
