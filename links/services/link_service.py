import secrets
from collections.abc import Iterable

from django.db import IntegrityError, transaction
from django.db.models import F, QuerySet

from ..models import Link
from .analytics_service import LinkAnalyticsService
from .constants import ALFABETO_BASE62, CODIGOS_RESERVADOS
from .qrcode_service import QRCodeService


class LinkServices:
    """Orquestra as regras de negócio de criação, resolução e gestão de links."""

    def __init__(self) -> None:
        """Inicializa a fachada compondo os serviços de analytics e QR Code.

        :return: ``None``.
        """
        self.analytics = LinkAnalyticsService()
        self.qrcode = QRCodeService()

    def criar_codigo(self, tamanho_codigo: int = 6) -> str:
        """Gera um código aleatório seguro utilizando o alfabeto Base62.

        :param tamanho_codigo: Quantidade de caracteres do código gerado (padrão: ``6``).
        :return: String aleatória composta por letras (a-z, A-Z) e dígitos (0-9).
        """
        return "".join(secrets.choice(ALFABETO_BASE62) for _ in range(tamanho_codigo))

    def criar_link(
        self,
        url_original: str,
        codigo_personalizado: str | None = None,
        usuario=None,
        qtd_tentativas: int = 5,
    ) -> Link:
        """Cria e persiste um novo ``Link`` com código personalizado ou aleatório.

        :param url_original: URL completa de destino a ser encurtada.
        :param codigo_personalizado: Slug opcional escolhido pelo usuário.
        :param usuario: Usuário autenticado dono do link, ou ``None`` para visitante.
        :param qtd_tentativas: Número máximo de tentativas em caso de colisão aleatória.
        :return: Instância recém-criada do model ``Link``.
        :raises ValueError: Se o código personalizado for reservado ou já estiver em uso.
        :raises RuntimeError: Se não for possível gerar código único após ``qtd_tentativas``.
        """
        if codigo_personalizado:
            if codigo_personalizado.lower() in CODIGOS_RESERVADOS:
                raise ValueError("Esse código é reservado. Escolha outro.")
            try:
                with transaction.atomic():
                    return Link.objects.create(
                        url_original=url_original,
                        codigo=codigo_personalizado,
                        usuario=usuario,
                    )
            except IntegrityError:
                raise ValueError("Esse código já está em uso. Escolha outro.")

        for _ in range(qtd_tentativas):
            codigo = self.criar_codigo()
            if codigo.lower() in CODIGOS_RESERVADOS:
                continue
            try:
                with transaction.atomic():
                    return Link.objects.create(
                        url_original=url_original,
                        codigo=codigo,
                        usuario=usuario,
                    )
            except IntegrityError:
                continue

        raise RuntimeError(
            f"Não foi possível gerar um código único após {qtd_tentativas} tentativas."
        )

    def resolver_link(self, codigo: str, contar: bool = True) -> str | None:
        """Resolve um código curto ativo para sua URL original e contabiliza o acesso.

        :param codigo: Código curto recebido na rota de redirecionamento.
        :param contar: Quando ``True``, incrementa ``total_acesso`` atomicamente no banco.
        :return: URL original de destino, ou ``None`` se o link não existir ou estiver inativo.
        """
        ativos = Link.objects.filter(codigo=codigo, ativo=True)
        link = ativos.first()
        if link is None:
            return None
        if contar:
            ativos.update(total_acesso=F("total_acesso") + 1)
        return link.url_original

    def alterar_status(self, codigo: str, ativo: bool) -> Link:
        """Ativa ou desativa o redirecionamento de um link existente.

        :param codigo: Código curto do link a atualizar.
        :param ativo: Novo estado booleano (``True`` para ativo, ``False`` para inativo).
        :return: Instância atualizada do model ``Link``.
        """
        link = Link.objects.get(codigo=codigo)
        link.ativo = ativo
        link.save(update_fields=["ativo"])
        return link

    def excluir_link(self, codigo: str) -> None:
        """Remove permanentemente um link do banco de dados.

        :param codigo: Código curto do link a excluir.
        :return: ``None``.
        """
        link = Link.objects.get(codigo=codigo)
        link.delete()

    def vincular_links_sessao(self, codigos: Iterable[str], usuario) -> int:
        """Associa links anônimos criados na sessão à conta de um usuário autenticado.

        :param codigos: Coleção de códigos curtos presentes na sessão do navegador.
        :param usuario: Usuário autenticado que receberá a posse dos links anônimos.
        :return: Quantidade de registros atualizados no banco de dados.
        """
        if not codigos or usuario is None:
            return 0
        return Link.objects.filter(
            codigo__in=codigos,
            usuario__isnull=True,
        ).update(usuario=usuario)

    def listar_links_visiveis(
        self,
        usuario=None,
        codigos_sessao: Iterable[str] = (),
    ) -> QuerySet[Link]:
        """Retorna os links pertencentes ao usuário logado ou à sessão anônima.

        :param usuario: Usuário da requisição (autenticado ou anônimo).
        :param codigos_sessao: Códigos armazenados na sessão do navegador.
        :return: ``QuerySet`` filtrado com os links visíveis.
        """
        if usuario and usuario.is_authenticated:
            return Link.objects.filter(usuario=usuario)
        return Link.objects.filter(codigo__in=codigos_sessao)

    def pode_gerenciar_link(
        self,
        link: Link,
        usuario=None,
        codigos_sessao: Iterable[str] = (),
    ) -> bool:
        """Verifica se o solicitante tem permissão para alterar, excluir ou gerar QR do link.

        :param link: Instância do model ``Link`` alvo da operação.
        :param usuario: Usuário da requisição (autenticado ou anônimo).
        :param codigos_sessao: Códigos armazenados na sessão do navegador.
        :return: ``True`` se o solicitante for o dono do link; caso contrário, ``False``.
        """
        if usuario and usuario.is_authenticated and link.usuario_id == usuario.id:
            return True
        return link.usuario_id is None and link.codigo in codigos_sessao

    def obter_estatisticas(self, usuario) -> dict:
        """Delega o cálculo de estatísticas de links ao ``LinkAnalyticsService``.

        :param usuario: Usuário autenticado dono dos links.
        :return: Dicionário com métricas agregadas para o painel.
        """
        return self.analytics.obter_estatisticas(usuario)

    def gerar_qrcode_svg(self, url: str) -> bytes:
        """Delega a geração do QR Code vetorial ao ``QRCodeService``.

        :param url: URL absoluta do link curto.
        :return: Conteúdo do QR Code em formato SVG (``bytes``).
        """
        return self.qrcode.gerar_svg(url)
