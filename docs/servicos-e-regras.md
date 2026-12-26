# Serviços e Regras de Negócio

As regras de negócio residem em `links/services/` sob a fachada `LinkServices`.

## Módulos

- `constants.py`: `ALFABETO_BASE62` e `CODIGOS_RESERVADOS`.
- `link_service.py`: geração de códigos, criação, resolução, alteração de status, exclusão, permissão e vinculação de sessão.
- `analytics_service.py`: agregação de estatísticas por usuário.
- `qrcode_service.py`: geração de QR Code SVG em memória.

## Geração de códigos e colisões

- **Base62:** `string.ascii_letters + string.digits` (62 caracteres). Com 6 posições, o espaço total é de $62^6 = 56.800.235.584$ combinações. A seleção usa `secrets.choice`.
- **Código personalizado:** rejeita termos em `CODIGOS_RESERVADOS` (case-insensitive) e duplicidades (`IntegrityError` dentro de `transaction.atomic()`), lançando `ValueError`.
- **Código aleatório:** executa até `qtd_tentativas=5` iterações ignorando códigos reservados ou colisões; ao esgotar as tentativas, lança `RuntimeError`.

```python
CODIGOS_RESERVADOS = {
    "static",
    "admin",
    "links",
    "entrar",
    "cadastro",
    "sair",
    "painel",
}
```

## Contagem atômica de acessos

`resolver_link(codigo, contar=True)` consulta links com `ativo=True` e executa incremento atômico no banco via `F("total_acesso") + 1`, evitando condição de corrida em acessos concorrentes.

## Visibilidade, permissão e sessão

- `listar_links_visiveis(usuario, codigos_sessao)`: filtra por `usuario` quando autenticado ou por `codigo__in=codigos_sessao` para visitantes.
- `pode_gerenciar_link(link, usuario, codigos_sessao)`: valida posse pelo `usuario_id` ou, para links anônimos (`usuario_id is None`), presença em `codigos_sessao`.
- `vincular_links_sessao(codigos, usuario)`: transfere links anônimos da sessão para o usuário autenticado em um único `UPDATE`.

## Métricas e QR Code

- `LinkAnalyticsService.obter_estatisticas(usuario)`: calcula `total_links`, `total_cliques` (`Sum("total_acesso")`), `links_ativos`, `links_inativos` e `link_mais_clicado`.
- `QRCodeService.gerar_svg(url)`: utiliza `segno` com `io.BytesIO` para gerar SVG em memória (`dark="#15192e"`, `light="#fefdf9"`).
