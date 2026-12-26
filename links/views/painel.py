from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.views.generic import ListView

from ..forms import LinkForm
from ..mixins import LinkServiceMixin
from ..models import Link


class PainelView(LoginRequiredMixin, LinkServiceMixin, ListView):
    """Exibe o painel autenticado com métricas agregadas e listagem de links."""

    model = Link
    template_name = "links/painel.html"
    context_object_name = "links"

    def get_queryset(self) -> QuerySet[Link]:
        """Filtra apenas os links pertencentes ao usuário autenticado.

        :return: ``QuerySet`` contendo os links do usuário logado.
        """
        srv = self.service
        return srv.listar_links_visiveis(usuario=self.request.user)

    def get_context_data(self, **kwargs) -> dict:
        """Injeta o formulário rápido e as estatísticas no contexto do painel.

        :param kwargs: Argumentos adicionais encaminhados pelo ``ListView``.
        :return: Dicionário de contexto ``ctx`` enviado ao template ``links/painel.html``.
        """
        ctx = super().get_context_data(**kwargs)
        srv = self.service
        ctx["form"] = LinkForm()
        ctx["stats"] = srv.obter_estatisticas(self.request.user)
        return ctx
