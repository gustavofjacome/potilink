from django.db.models import Sum

from ..models import Link


class LinkAnalyticsService:
    """Agrega métricas e estatísticas dos links de um usuário."""

    def obter_estatisticas(self, usuario) -> dict:
        """Calcula os indicadores resumidos de todos os links de um usuário.

        :param usuario: Instância do usuário autenticado dono dos links.
        :return: Dicionário com ``total_links``, ``total_cliques``, ``links_ativos``,
            ``links_inativos`` e ``link_mais_clicado`` (``Link`` ou ``None``).
        """
        links_usuario = Link.objects.filter(usuario=usuario)
        total_links = links_usuario.count()
        total_cliques = links_usuario.aggregate(total=Sum("total_acesso"))["total"] or 0
        links_ativos = links_usuario.filter(ativo=True).count()
        link_mais_clicado = links_usuario.order_by("-total_acesso", "-criado_em").first()

        return {
            "total_links": total_links,
            "total_cliques": total_cliques,
            "links_ativos": links_ativos,
            "links_inativos": total_links - links_ativos,
            "link_mais_clicado": link_mais_clicado,
        }
