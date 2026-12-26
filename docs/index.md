# Potilink

Encurtador de URLs desenvolvido em Python e Django com suporte a códigos aleatórios (Base62), slugs personalizados, sessões para visitantes, contas de usuário, painel de estatísticas e geração de QR Code em SVG.

## Modos de operação

- **Visitante anônimo:** cria e gerencia links sem autenticação; o escopo de visibilidade e permissão é controlado por `request.session`.
- **Usuário autenticado:** vincula links à conta via `ForeignKey(User)`, acessa métricas agregadas em `/painel/` e absorve links anônimos criados previamente na mesma sessão.

## Stack

| Camada | Tecnologia | Uso |
| --- | --- | --- |
| Backend | Python 3.12+ / Django 6.1 | Roteamento, ORM, sessões, autenticação e views |
| Banco de dados | SQLite (dev) / PostgreSQL (produção) | Persistência de links, usuários e sessões |
| Estáticos | WhiteNoise | Servir arquivos estáticos em produção |
| Servidor WSGI/ASGI | Gunicorn + Uvicorn | Execução em produção no Render |
| QR Code | `segno` | Geração vetorial SVG em memória |
| Frontend | HTML + CSS modular + JavaScript | Interface responsiva com tema claro e escuro |
| Documentação | MkDocs + Material + `mkdocstrings` | Documentação técnica e referência de código |

## Índice

- [Arquitetura](arquitetura.md)
- [Modelos e Banco](modelos-e-banco.md)
- [Serviços e Regras](servicos-e-regras.md)
- [Rotas e Views](rotas-e-views.md)
- [Referência de Código](referencia-codigo.md)
- [Frontend e Design](frontend-e-design.md)
- [Operação e Deploy](operacao-e-deploy.md)
