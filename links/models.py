from django.conf import settings
from django.db import models


class Link(models.Model):
    """Representa um link encurtado armazenado no banco de dados."""

    url_original = models.URLField(max_length=2048)
    codigo = models.CharField(max_length=30, unique=True)
    ativo = models.BooleanField(default=True)
    total_acesso = models.PositiveIntegerField(default=0)
    criado_em = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="links",
    )

    class Meta:
        ordering = ["-criado_em"]

    def __str__(self) -> str:
        """Retorna uma representação legível do link para logs e admin.

        :return: String no formato ``"<codigo> -> <url_original>"``.
        """
        return f"{self.codigo} -> {self.url_original}"
