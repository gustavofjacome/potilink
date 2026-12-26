from urllib.parse import urlparse

from django import forms


class LinkForm(forms.Form):
    """Formulário de entrada e validação para encurtamento de URLs."""

    url_original = forms.URLField(
        max_length=2048,
        label="URL para encurtar",
        widget=forms.URLInput(
            attrs={"placeholder": "https://exemplo.com"}
        ),
        error_messages={
            "required": "Cole um link válido, como https://exemplo.com/pagina",
            "invalid": "Cole um link válido, como https://exemplo.com/pagina",
        },
    )
    codigo_personalizado = forms.SlugField(
        max_length=30,
        required=False,
        label="Código personalizado (opcional)",
        error_messages={
            "invalid": "Use apenas letras, números, hífen (-) ou underline (_).",
        },
    )

    def __init__(self, *args, host_atual: str | None = None, **kwargs):
        """Inicializa o formulário com o host atual para prevenir loops.

        :param args: Argumentos posicionais encaminhados ao ``forms.Form``.
        :param host_atual: Host da requisição atual (ex.: ``"127.0.0.1:8000"``).
        :param kwargs: Argumentos nomeados encaminhados ao ``forms.Form``.
        :return: ``None``.
        """
        super().__init__(*args, **kwargs)
        self.host_atual = (host_atual or "").lower()

    def clean_url_original(self) -> str:
        """Valida o esquema da URL e impede encurtar o próprio domínio.

        :return: URL original validada e normalizada.
        :raises forms.ValidationError: Se o esquema não for HTTP/HTTPS ou apontar para o próprio host.
        """
        url = self.cleaned_data["url_original"]
        parsed = urlparse(url)

        if parsed.scheme not in {"http", "https"}:
            raise forms.ValidationError(
                "Use apenas links que comecem com http:// ou https://."
            )

        if self.host_atual and parsed.netloc.lower() == self.host_atual:
            raise forms.ValidationError(
                "Você não pode encurtar um link que já pertence ao Potilink."
            )

        return url
