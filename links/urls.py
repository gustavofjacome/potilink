from django.urls import path

from .views import *

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("entrar/", EntrarView.as_view(), name="entrar"),
    path("cadastro/", CadastroView.as_view(), name="cadastro"),
    path("sair/", SairView.as_view(), name="sair"),
    path("painel/", PainelView.as_view(), name="painel"),
    path("links/<str:codigo>/status/", AlterarStatusLinkView.as_view(), name="alterar_status"),
    path("links/<str:codigo>/excluir/", ExcluirLinkView.as_view(), name="excluir_link"),
    path("links/<str:codigo>/qrcode/", QRCodeLinkView.as_view(), name="qrcode_link"),
    path("<str:codigo>/", RedirecionarLinkView.as_view(), name="redirecionar"),
]
