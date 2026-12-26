from django.core.exceptions import PermissionDenied
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponseBase
from django.shortcuts import get_object_or_404

from .models import Link
from .services import LinkServices


class LinkServiceMixin:
    """Disponibiliza o ``LinkServices`` e helpers de sessão para as views."""

    SESSION_KEY = "meus_codigos"
    service_class = LinkServices

    def get_service(self) -> LinkServices:
        """Instancia a classe de serviço configurada em ``service_class``.

        :return: Nova instância de ``LinkServices``.
        """
        return self.service_class()

    @property
    def service(self) -> LinkServices:
        """Retorna a instância de serviço reutilizada durante o ciclo da view.

        :return: Instância em cache de ``LinkServices``.
        """
        if not hasattr(self, "_service"):
            self._service = self.get_service()
        return self._service

    def get_codigos_sessao(self) -> list[str]:
        """Obtém a lista de códigos curtos salvos na sessão do visitante.

        :return: Lista de códigos criados na sessão atual (ou lista vazia).
        """
        return self.request.session.get(self.SESSION_KEY, [])

    def adicionar_codigo_sessao(self, codigo: str) -> None:
        """Adiciona um código recém-criado à sessão do visitante sem duplicatas.

        :param codigo: Código curto do link criado.
        :return: ``None``.
        """
        codigos = list(self.get_codigos_sessao())
        if codigo not in codigos:
            codigos.append(codigo)
            self.request.session[self.SESSION_KEY] = codigos

    def remover_codigo_sessao(self, codigo: str) -> None:
        """Remove um código específico da lista armazenada na sessão.

        :param codigo: Código curto do link a remover da sessão.
        :return: ``None``.
        """
        codigos = [c for c in self.get_codigos_sessao() if c != codigo]
        self.request.session[self.SESSION_KEY] = codigos

    def consumir_codigos_sessao(self) -> list[str]:
        """Remove e retorna todos os códigos da sessão atual.

        Usado ao autenticar ou cadastrar um usuário para migrar seus links
        anônimos para a conta.

        :return: Lista de códigos que estavam armazenados na sessão.
        """
        return self.request.session.pop(self.SESSION_KEY, [])

    def get_links_visiveis(self) -> QuerySet[Link]:
        """Retorna os links visíveis para o usuário autenticado ou sessão atual.

        :return: ``QuerySet`` contendo os objetos ``Link`` visíveis na requisição.
        """
        srv = self.service
        return srv.listar_links_visiveis(
            usuario=self.request.user,
            codigos_sessao=self.get_codigos_sessao(),
        )


class LinkGerenciavelMixin(LinkServiceMixin):
    """Garante que o link existe (404) e pertence ao usuário ou sessão (403)."""

    def dispatch(self, request: HttpRequest, *args, **kwargs) -> HttpResponseBase:
        """Valida existência e permissão sobre o link antes de executar o handler HTTP.

        :param request: Requisição HTTP recebida pelo Django.
        :param args: Argumentos posicionais capturados pela URL.
        :param kwargs: Argumentos nomeados da URL (espera ``codigo``).
        :return: Resposta HTTP produzida pela view filha.
        :raises Http404: Se nenhum link corresponder ao ``codigo`` informado.
        :raises PermissionDenied: Se o link pertencer a outro usuário ou sessão.
        """
        codigo = kwargs.get("codigo")
        link = get_object_or_404(Link, codigo=codigo)
        srv = self.service

        if not srv.pode_gerenciar_link(
            link,
            usuario=request.user,
            codigos_sessao=self.get_codigos_sessao(),
        ):
            raise PermissionDenied("Você não tem permissão para gerenciar este link.")

        self.link = link
        return super().dispatch(request, *args, **kwargs)
