import io

import segno


class QRCodeService:
    """Gera QR Codes vetoriais (SVG) em memória."""

    def gerar_svg(self, url: str) -> bytes:
        """Gera a representação binária de um QR Code SVG para a URL informada.

        :param url: Endereço absoluto que será codificado no QR Code.
        :return: Conteúdo do arquivo SVG em ``bytes``.
        """
        buffer = io.BytesIO()
        qr = segno.make(url)
        qr.save(buffer, kind="svg", scale=8, border=2, dark="#15192e", light="#fefdf9")
        return buffer.getvalue()
