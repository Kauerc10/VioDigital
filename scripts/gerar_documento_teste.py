"""Gera o documento de teste sintético (CRLV-e fictício) usado na página /documentos.

O QR Code é assinado com uma chave RSA descartável gerada na hora, que NÃO consta
no repositório oficial de certificados. Por isso o VioDigital decodifica os campos,
mas corretamente exibe "Assinatura Inválida / Não Autêntico". Nenhuma chave de teste é
adicionada ao catálogo de confiança e nenhum dado real é usado.

Uso (na raiz do repositório, com `pip install -e ".[dev]"`):
    python scripts/gerar_documento_teste.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import qrcode  # noqa: E402
from cryptography.hazmat.primitives import hashes  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import padding, rsa  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from tests.conftest import build_multiblock_qr  # noqa: E402
from tests.test_crlv import CRLV_FIELDS, TIMESTAMP  # noqa: E402

OUTPUT = ROOT / "src" / "viodigital" / "web" / "static" / "exemplo-crlv-teste.png"


def _font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default()


def build_sample() -> Image.Image:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    def sign(data: bytes) -> bytes:
        return key.sign(data, padding.PKCS1v15(), hashes.SHA256())

    payload = build_multiblock_qr(
        CRLV_FIELDS, version=4, template_id=70, timestamp=TIMESTAMP, sign=sign
    )
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=9, border=4)
    qr.add_data(payload.decode("latin-1"))
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    width = max(900, qr_img.width + 120)
    height = qr_img.height + 330
    page = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(page)

    draw.rectangle([0, 0, width, 120], fill=(180, 30, 30))
    draw.text((40, 24), "DOCUMENTO DE TESTE", fill="white", font=_font(40, True))
    draw.text((40, 76), "Dados fictícios · assinatura de teste · sem valor legal", fill="white", font=_font(22))

    draw.text((40, 150), "CRLV-e SINTÉTICO — JOAO DA SILVA · placa ABC1D23", fill=(40, 40, 40), font=_font(26, True))
    draw.text(
        (40, 195),
        "Gerado por scripts/gerar_documento_teste.py com chave descartável.",
        fill=(90, 90, 90),
        font=_font(18),
    )
    page.paste(qr_img, ((width - qr_img.width) // 2, 250))
    draw.text(
        (40, height - 50),
        "Resultado esperado: campos lidos e selo 'Assinatura Inválida / Não Autêntico'.",
        fill=(90, 90, 90),
        font=_font(18),
    )
    return page


def main() -> None:
    build_sample().save(OUTPUT, optimize=False)
    print(f"Documento de teste salvo em {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
