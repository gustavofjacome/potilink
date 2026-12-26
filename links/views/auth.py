from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.views import LoginView, LogoutView
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView

from ..mixins import LinkServiceMixin


class EntrarView(LinkServiceMixin, LoginView):
    """Autentica um usuário existente e vincula links da sessão à conta."""

    template_name = "auth/entrar.html"
    redirect_authenticated_user = True

    def form_valid(self, form: AuthenticationForm) -> HttpResponse:
        """Conclui o login e transfere links anônimos da sessão para o usuário.

        :param form: Formulário de autenticação validado pelo Django.
        :return: Redirecionamento ``302`` para a URL de destino pós-login.
        """
        response = super().form_valid(form)
        srv = self.service
        srv.vincular_links_sessao(
            self.consumir_codigos_sessao(),
            self.request.user,
        )
        return response


class CadastroView(LinkServiceMixin, CreateView):
    """Cria uma nova conta de usuário, autentica e vincula links da sessão."""

    template_name = "auth/cadastro.html"
    form_class = UserCreationForm
    success_url = reverse_lazy("painel")

    def dispatch(self, request: HttpRequest, *args, **kwargs) -> HttpResponseBase:
        """Redireciona usuários já autenticados diretamente para o painel.

        :param request: Requisição HTTP recebida pelo Django.
        :param args: Argumentos posicionais da URL.
        :param kwargs: Argumentos nomeados da URL.
        :return: Redirecionamento para ``painel`` ou fluxo padrão do ``CreateView``.
        """
        if request.user.is_authenticated:
            return redirect("painel")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form: UserCreationForm) -> HttpResponse:
        """Salva o usuário, realiza login automático e vincula links da sessão.

        :param form: Formulário ``UserCreationForm`` validado pelo Django.
        :return: Redirecionamento ``302`` para ``painel``.
        """
        response = super().form_valid(form)
        login(self.request, self.object)
        srv = self.service
        srv.vincular_links_sessao(
            self.consumir_codigos_sessao(),
            self.object,
        )
        return response


class SairView(LogoutView):
    """Encerra a sessão autenticada do usuário via ``POST``."""
