from __future__ import annotations

import base64
import logging
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

from viodigital.core import DigitalDocumentChecker, present
from viodigital.core.__meta__ import __version__
from viodigital.core.exceptions import DigitalDocumentError, QRCodeNotFoundError
from viodigital.seo import SEO_DOC_PAGES, render_seo_page

app = FastAPI(
    title="VioDigital API",
    description="Verificador e decodificador offline de CRLV-e, CNH, ATPV-e, CIN e +160 documentos oficiais Serpro/VIO",
    version=__version__,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


_HTML_PAGE_PATHS = frozenset({"/", "/documentos", "/apoiar", "/privacidade", "/api-comercial"})


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; connect-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' blob:; worker-src 'self' blob:; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; font-src 'self'; manifest-src 'self';"
    )
    response.headers["Permissions-Policy"] = "camera=(self)"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"

    path = request.url.path
    if "Cache-Control" not in response.headers:
        if path.startswith("/static/vendor/"):
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        elif (
            (path.startswith("/static/") and not path.startswith("/static/vendor/"))
            or path in _HTML_PAGE_PATHS
            or path.startswith("/validar-")
            or path.endswith(".html")
        ):
            response.headers["Cache-Control"] = "no-cache"

    return response

MAX_UPLOAD_SIZE = 15 * 1024 * 1024  # 15 MB

logger = logging.getLogger("viodigital.api")
_checker = DigitalDocumentChecker()
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
SRC_WEB_DIR = Path(__file__).resolve().parent.parent / "web"
DIST_DIR = ROOT_DIR / "dist"
# Prioriza o código-fonte ao vivo em execução local para refletir alterações imediatamente
WEB_DIR = SRC_WEB_DIR if (SRC_WEB_DIR / "index.html").exists() else DIST_DIR

# Provisiona e atualiza os ativos de runtime do navegador (ex: wheel WASM atualizada)
try:
    from viodigital.build_static import ensure_runtime_assets
    ensure_runtime_assets(WEB_DIR)
except Exception as _e:
    logger.warning("Provisionamento de ativos de runtime do navegador adiado: %s", _e)


class VerifyBase64Request(BaseModel):
    data: str
    filename: Optional[str] = None


_format_result = present


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "VioDigital", "version": __version__}


@app.get("/api/version")
async def version_info():
    from viodigital.build_static import compute_engine_hash

    return JSONResponse(
        content={"version": __version__, "build_hash": compute_engine_hash()},
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )


@app.get("/sw.js")
async def service_worker():
    sw_file = WEB_DIR / "sw.js"
    if not sw_file.exists():
        raise HTTPException(status_code=404)
    from viodigital.build_static import compute_engine_hash

    content = sw_file.read_text(encoding="utf-8").replace("__BUILD_HASH__", compute_engine_hash())
    return Response(
        content=content,
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )


@app.get("/manifest.json")
async def pwa_manifest():
    manifest_file = WEB_DIR / "manifest.json"
    if not manifest_file.exists():
        raise HTTPException(status_code=404)
    return Response(
        content=manifest_file.read_text(encoding="utf-8"),
        media_type="application/manifest+json",
    )


@app.get("/api/templates")
async def list_supported_templates():
    templates_list = []
    store = getattr(_checker, "templates", None)
    by_id = getattr(store, "_by_id", {}) if store else {}
    for tpl_id in sorted(by_id.keys()):
        tpl = by_id[tpl_id]
        templates_list.append({
            "id": tpl.id,
            "name": tpl.name,
            "owner": tpl.owner,
            "fields_count": len(tpl.field_names),
        })

    return {
        "total_templates": len(templates_list),
        "cin_supported": True,
        "templates": templates_list,
        "categories": [
            {
                "id": "transito_senatran",
                "title": "Trânsito e Veículos (SENATRAN / DETRAN / PRF)",
                "documents": [
                    "CRLV-e Digital (Templates 10, 12, 62, 70)",
                    "CRV-e RENAVE (Template 24)",
                    "CNH Digital e Física com Foto Biométrica (Templates 2, 4, 83)",
                    "ATPV-e — Autorização para Transferência de Propriedade (Template 43)",
                    "Placa Veicular Mercosul (Templates 11, 17)",
                    "Credencial de Estacionamento Idoso/PcD (Templates 95, 162)",
                    "Boletim de Acidente de Trânsito PRF (Templates 50, 51)",
                    "Carteira de Instrutor de Trânsito (Template 237)",
                ],
            },
            {
                "id": "identificacao_civil",
                "title": "Identificação Civil Nacional",
                "documents": [
                    "CIN — Carteira de Identidade Nacional / Novo RG (JWT ICP-Brasil ES512)",
                    "RG Digital Estadual (Templates 91, 92)",
                    "DNI — Documento Nacional de Identidade (Templates 8, 9, 73)",
                    "CPF Digital (Template 25)",
                    "Carteira de Identidade Estudantil MEC (Templates 23, 236)",
                ],
            },
            {
                "id": "marinha_nautica",
                "title": "Marinha do Brasil / Embarcações (DPC)",
                "documents": [
                    "TIE — Título de Inscrição de Embarcação PF e PJ (Templates 116, 118)",
                    "CHA — Carteira de Habilitação de Amador e Motonauta (Templates 97, 104, 110)",
                    "Certificados Marítimos DPC-1031, DPC-1033 e DPC-1034 (Templates 141, 151, 167)",
                ],
            },
            {
                "id": "defesa_seguranca",
                "title": "Exército, Armas (SFPC) e Segurança Pública",
                "documents": [
                    "CRAF — Certificado de Registro de Arma de Fogo (Template 52)",
                    "Guia de Tráfego de Armas e Munições — Exército (Template 53)",
                    "Identidades Militares do Exército e Força Aérea Brasileira (Templates 79, 108)",
                    "Identidades Funcionais de Polícia, Bombeiros, PM e GCM (Templates 102, 107, 122, 128, 160, 183, 191)",
                ],
            },
            {
                "id": "conselhos_funcionais",
                "title": "Conselhos Profissionais, Judiciário, MP e Defensoria",
                "documents": [
                    "Carteiras Profissionais CREA (PR, RS, RN, SE, CE, TO, AL)",
                    "Carteiras Profissionais CRA (incluindo CRA-SC, CRA-SP, CRA-RS, CRA-PR, CRA-ES, CRA-BA)",
                    "Carteiras Profissionais CREF, CREFITO, CFN e CONFERP",
                    "Identidades Funcionais de Magistrados (TJ), Ministério Público (MP) e Defensoria Pública (DPE)",
                ],
            },
            {
                "id": "saude_trabalho_tesouro",
                "title": "Saúde, Trabalho e Administração Federal",
                "documents": [
                    "Atestado Médico Digital — Ministério da Saúde (Template 31)",
                    "CAT — Comunicação de Acidente de Trabalho (Template 229)",
                    "Extrato CAUC, Recibos SICONFI e Nota CAPAG (Tesouro Nacional)",
                ],
            },
        ],
    }


@app.api_route("/robots.txt", methods=["GET", "HEAD"])
async def robots_txt():
    from viodigital.build_static import generate_robots_txt

    return PlainTextResponse(content=generate_robots_txt(), status_code=200)


@app.api_route("/sitemap.xml", methods=["GET", "HEAD"])
async def sitemap_xml():
    from viodigital.build_static import generate_sitemap_xml

    return Response(content=generate_sitemap_xml(), media_type="application/xml", status_code=200)


@app.api_route("/llms.txt", methods=["GET", "HEAD"])
async def llms_txt():
    from viodigital.build_static import generate_llms_txt

    llms_file = WEB_DIR / "llms.txt"
    content = llms_file.read_text(encoding="utf-8") if llms_file.exists() else generate_llms_txt()
    return PlainTextResponse(content=content, status_code=200)


@app.get("/404")
@app.get("/404.html")
async def not_found_page():
    html_404_file = WEB_DIR / "404.html"
    if html_404_file.exists():
        return HTMLResponse(content=html_404_file.read_text(encoding="utf-8"), status_code=404)
    return HTMLResponse(content="<h1>404 — Página Não Encontrada</h1>", status_code=404)


@app.exception_handler(404)
@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        if request.url.path.startswith("/api/"):
            return JSONResponse(status_code=404, content={"error": "NOT_FOUND", "message": "Endpoint não encontrado."})
        html_404_file = WEB_DIR / "404.html"
        if html_404_file.exists():
            return HTMLResponse(content=html_404_file.read_text(encoding="utf-8"), status_code=404)
        return HTMLResponse(content="<h1>404 — Página Não Encontrada</h1><p><a href='/'>Ir para o início</a></p>", status_code=404)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.get("/favicon.ico")
async def favicon():
    return Response(status_code=204)


@app.post("/api/documents/verify")
async def verify_document(file: UploadFile = File(...)):
    try:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="Arquivo vazio.")

        if len(content) > MAX_UPLOAD_SIZE:
            return JSONResponse(
                status_code=413,
                content={
                    "is_parsed": False,
                    "error": "PAYLOAD_TOO_LARGE",
                    "message": f"Arquivo excede o tamanho máximo permitido de {MAX_UPLOAD_SIZE // (1024 * 1024)}MB.",
                },
            )

        result = _checker.parse_file(content)
        return JSONResponse(_format_result(result))
    except QRCodeNotFoundError as exc:
        return JSONResponse(
            status_code=422,
            content={
                "is_parsed": False,
                "error": "QR_NOT_FOUND",
                "message": str(exc),
            },
        )
    except DigitalDocumentError as exc:
        return JSONResponse(
            status_code=400,
            content={
                "is_parsed": False,
                "error": "PARSE_ERROR",
                "message": str(exc),
            },
        )
    except Exception as exc:
        import logging

        logging.getLogger("viodigital.api").exception("Erro inesperado no processamento: %s", exc)
        return JSONResponse(
            status_code=500,
            content={
                "is_parsed": False,
                "error": "SERVER_ERROR",
                "message": "Erro interno ao processar documento. Tente novamente mais tarde.",
            },
        )


@app.post("/api/documents/verify-base64")
async def verify_document_base64(req: VerifyBase64Request):
    try:
        data_str = req.data
        if "," in data_str:
            data_str = data_str.split(",", 1)[1]

        content = base64.b64decode(data_str)
        if len(content) > MAX_UPLOAD_SIZE:
            return JSONResponse(
                status_code=413,
                content={
                    "is_parsed": False,
                    "error": "PAYLOAD_TOO_LARGE",
                    "message": f"Arquivo excede o tamanho máximo permitido de {MAX_UPLOAD_SIZE // (1024 * 1024)}MB.",
                },
            )

        result = _checker.parse_file(content)
        return JSONResponse(_format_result(result))
    except QRCodeNotFoundError as exc:
        return JSONResponse(
            status_code=422,
            content={
                "is_parsed": False,
                "error": "QR_NOT_FOUND",
                "message": str(exc),
            },
        )
    except Exception as exc:
        import logging

        logging.getLogger("viodigital.api").exception("Erro inesperado no processamento base64: %s", exc)
        return JSONResponse(
            status_code=500,
            content={
                "is_parsed": False,
                "error": "PROCESSING_ERROR",
                "message": "Erro interno ao processar documento. Tente novamente mais tarde.",
            },
        )


# Servir frontend estático e páginas dedicadas
if (WEB_DIR / "static").exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR / "static")), name="static")


def _serve_web_html(filename: str, *, fallback_to_src: bool = False) -> FileResponse:
    """Serve uma página HTML estática do diretório web ativo."""
    bases = dict.fromkeys((WEB_DIR, SRC_WEB_DIR)) if fallback_to_src else (WEB_DIR,)
    for base in bases:
        page = base / filename
        if page.exists():
            return FileResponse(page)
    raise HTTPException(status_code=404)


@app.get("/")
async def root():
    index_file = WEB_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "VioDigital API operacional. Frontend não localizado."}


@app.get("/documentos")
async def page_documentos() -> FileResponse:
    return _serve_web_html("documentos.html")


@app.get("/apoiar")
async def page_apoiar() -> FileResponse:
    return _serve_web_html("apoiar.html")


@app.get("/api-comercial")
async def page_api_comercial() -> FileResponse:
    return _serve_web_html("api.html")


@app.get("/privacidade")
async def page_privacidade() -> FileResponse:
    return _serve_web_html("privacidade.html", fallback_to_src=True)


@app.get("/validar-{slug}")
async def page_validar_documento(slug: str):
    if slug not in SEO_DOC_PAGES:
        raise HTTPException(status_code=404, detail="Página de documento não encontrada.")
    index_file = WEB_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404)

    html = render_seo_page(index_file.read_text(encoding="utf-8"), slug)
    return HTMLResponse(content=html, status_code=200)
