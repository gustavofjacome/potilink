from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import FormView, RedirectView
from django.views.generic.base import View

from ..forms import LinkForm
from ..mixins import LinkGerenciavelMixin, LinkServiceMixin


class HomeView(LinkServiceMixin, FormView):
    """Renderiza a página inicial e processa a criação de novos links curtos."""

    template_name = "links/home.html"
    form_class = LinkForm

    def _eh_destino_painel(self) -> bool:
        """Indica se o envio do formulário partiu do painel autenticado.

        :return: ``True`` quando ``next=painel`` e o usuário está autenticado.
        """
        return (
            self.request.POST.get("next") == "painel"
            and self.request.user.is_authenticated
        )

    def get_form_kwargs(self) -> dict:
        """Adiciona o host atual aos argumentos do ``LinkForm`` para evitar loops.

        :return: Dicionário de argumentos nomeados para instanciar o formulário.
        """
        kwargs = super().get_form_kwargs()
        kwargs["host_atual"] = self.request.get_host()
        return kwargs

    def get_template_names(self) -> list[str]:
        """Seleciona o template adequado conforme a origem da requisição.

        :return: Lista contendo o caminho do template a renderizar.
        """
        if self._eh_destino_painel():
            return ["links/painel.html"]
        return [self.template_name]

    def get_success_url(self) -> str:
        """Define a URL de redirecionamento após criar o link com sucesso.

        :return: URL resolvida para ``painel`` ou ``home``.
        """
        if self._eh_destino_painel():
            return reverse("painel")
        return reverse("home")

    def get_context_data(self, **kwargs) -> dict:
        """Monta o contexto com os links visíveis e estatísticas quando no painel.

        :param kwargs: Argumentos adicionais encaminhados pelo ``FormView``.
        :return: Dicionário de contexto ``ctx`` enviado ao template.
        """
        ctx = super().get_context_data(**kwargs)
        ctx["links"] = self.get_links_visiveis()
        if self._eh_destino_painel():
            srv = self.service
            ctx["stats"] = srv.obter_estatisticas(self.request.user)
        return ctx

    def form_valid(self, form: LinkForm) -> HttpResponse:
        """Cria o link via ``LinkServices`` e registra na sessão se for visitante.

        :param form: Instância validada de ``LinkForm``.
        :return: Redirecionamento ``302`` em caso de sucesso, ou re-renderização com erro.
        """
        srv = self.service
        url_original = form.cleaned_data["url_original"]
        codigo_personalizado = form.cleaned_data["codigo_personalizado"]
        usuario = self.request.user if self.request.user.is_authenticated else None

        try:
            link = srv.criar_link(
                url_original,
                codigo_personalizado=codigo_personalizado,
                usuario=usuario,
            )
        except ValueError as erro:
            form.add_error("codigo_personalizado", str(erro))
            return self.form_invalid(form)

        if usuario is None:
            self.adicionar_codigo_sessao(link.codigo)

        return super().form_valid(form)


class RedirecionarLinkView(LinkServiceMixin, RedirectView):
    """Resolve um código curto ativo e redireciona para a URL original."""

    permanent = False

    def get_redirect_url(self, *args, **kwargs) -> str:
        """Resolve o código curto e contabiliza o clique antes de redirecionar.

        :param args: Argumentos posicionais da URL.
        :param kwargs: Argumentos nomeados da URL (espera ``codigo``).
        :return: URL original de destino para o redirecionamento ``302``.
        :raises Http404: Se o código não existir ou o link estiver inativo.
        """
        srv = self.service
        url_original = srv.resolver_link(kwargs["codigo"])

        if url_original is None:
            raise Http404("Link não encontrado!")

        return url_original


class AlterarStatusLinkView(LinkGerenciavelMixin, View):
    """Alterna o estado ativo/inativo de um link gerenciável."""

    def post(self, request: HttpRequest, codigo: str) -> HttpResponse:
        """Inverte o campo ``ativo`` do link e redireciona para a tela de origem.

        :param request: Requisição HTTP ``POST``.
        :param codigo: Código curto do link validado pelo ``LinkGerenciavelMixin``.
        :return: Redirecionamento ``302`` para ``painel`` ou ``home``.
        """
        srv = self.service
        srv.alterar_status(self.link.codigo, not self.link.ativo)

        if request.POST.get("next") == "painel" and request.user.is_authenticated:
            return redirect("painel")
        return redirect("home")


class ExcluirLinkView(LinkGerenciavelMixin, View):
    """Exclui permanentemente um link gerenciável."""

    def post(self, request: HttpRequest, codigo: str) -> HttpResponse:
        """Remove o link do banco (e da sessão, se anônimo) e redireciona.

        :param request: Requisição HTTP ``POST``.
        :param codigo: Código curto do link validado pelo ``LinkGerenciavelMixin``.
        :return: Redirecionamento ``302`` para ``painel`` ou ``home``.
        """
        srv = self.service
        srv.excluir_link(self.link.codigo)
        if not request.user.is_authenticated:
            self.remover_codigo_sessao(self.link.codigo)

        if request.POST.get("next") == "painel" and request.user.is_authenticated:
            return redirect("painel")
        return redirect("home")


class QRCodeLinkView(LinkGerenciavelMixin, View):
    """Serve o QR Code em formato SVG para um link gerenciável."""

    def get(self, request: HttpRequest, codigo: str) -> HttpResponse:
        """Gera e retorna o QR Code SVG do link, com suporte opcional a download.

        :param request: Requisição HTTP ``GET`` (aceita query param ``download=1``).
        :param codigo: Código curto do link validado pelo ``LinkGerenciavelMixin``.
        :return: ``HttpResponse`` com ``content_type="image/svg+xml"``.
        """
        srv = self.service
        url_curta = request.build_absolute_uri(
            reverse("redirecionar", args=[self.link.codigo])
        )
        svg_bytes = srv.gerar_qrcode_svg(url_curta)

        response = HttpResponse(svg_bytes, content_type="image/svg+xml")
        if request.GET.get("download") == "1":
            response["Content-Disposition"] = (
                f'attachment; filename="potilink-{self.link.codigo}.svg"'
            )
        return response
