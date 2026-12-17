"""SEO do VioDigital: fonte única para landing pages, dados estruturados e sitemap.

Usado tanto pelo build estático (``build_static.py``) quanto pelo servidor local
(``api/app.py``), para que as duas rotas nunca divirjam.

O domínio canônico padrão é ``https://vioweb.vercel.app``. Ao registrar um domínio
próprio, basta definir a variável de ambiente ``VIODIGITAL_SITE_URL`` no build
(ex.: Vercel > Settings > Environment Variables); todas as URLs absolutas do site
estático (canonical, OpenGraph, JSON-LD, sitemap, robots e llms.txt) são reescritas.
"""
from __future__ import annotations

import html as _html
import json
import os
import re
from typing import Any, Dict, Iterable, List, Tuple
from urllib.parse import urlsplit

from viodigital.seo_content import CORE_PAGES, OFFICIAL_QA, PRIVACY_QA, SEO_DOC_PAGES, howto_qa

DEFAULT_SITE_URL = "https://vioweb.vercel.app"
GITHUB_URL = "https://github.com/Kauerc10/VioDigital"

# Ordem estável para sitemap e links internos.
LANDING_ORDER: Tuple[str, ...] = tuple(SEO_DOC_PAGES.keys())
_PRIORITY = {"crlv": "0.9", "cnh": "0.9", "atpv": "0.9", "cin": "0.9"}


_HOST_RE = re.compile(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)*")


def _normalize_origin(raw: str) -> str:
    """Valida e normaliza uma origem HTTP(S): ``esquema://host[:porta]``, sem barra final."""
    value = raw.strip()
    try:
        parts = urlsplit(value)
        port = parts.port
    except ValueError as exc:
        raise ValueError(f"VIODIGITAL_SITE_URL inválida: {raw!r} ({exc})") from exc
    host = (parts.hostname or "").lower()
    problems = []
    if parts.scheme not in ("http", "https"):
        problems.append("use http:// ou https://")
    if not host or not _HOST_RE.fullmatch(host):
        problems.append("host inválido")
    if parts.username is not None or parts.password is not None:
        problems.append("sem credenciais")
    if parts.path not in ("", "/") or parts.query or parts.fragment or "?" in value or "#" in value:
        problems.append("sem caminho, query ou fragmento")
    if problems:
        raise ValueError(f"VIODIGITAL_SITE_URL inválida ({'; '.join(problems)}): {raw!r}")
    netloc = host if port is None else f"{host}:{port}"
    return f"{parts.scheme}://{netloc}"


def get_site_url() -> str:
    """Origem canônica do site (sem barra final), configurável por VIODIGITAL_SITE_URL."""
    raw = os.environ.get("VIODIGITAL_SITE_URL", "").strip()
    return _normalize_origin(raw) if raw else DEFAULT_SITE_URL


_DEFAULT_HOST = DEFAULT_SITE_URL.split("://", 1)[1]
# Referência ao domínio padrão (com ou sem esquema), mas nunca dentro de outro host
# (ex.: ``docs.vioweb.vercel.app`` ou ``vioweb.vercel.app.exemplo``).
_DEFAULT_REF_RE = re.compile(rf"(?P<scheme>https?://)?(?<![\w.-]){re.escape(_DEFAULT_HOST)}(?![\w-]|\.\w)")


def apply_site_url(text: str) -> str:
    """Reescreve as referências ao domínio padrão pelo domínio configurado (no-op quando iguais).

    Uma única passada: o texto já substituído nunca é reprocessado, então um novo domínio
    que contenha o padrão (ex.: ``docs.vioweb.vercel.app``) não é duplicado.
    """
    site = get_site_url()
    if site == DEFAULT_SITE_URL:
        return text
    site_host = site.split("://", 1)[1]
    return _DEFAULT_REF_RE.sub(lambda m: site if m.group("scheme") else site_host, text)


def page_url(slug: str) -> str:
    return f"{get_site_url()}/validar-{slug}"


def faq_for(slug: str) -> List[Tuple[str, str]]:
    meta = SEO_DOC_PAGES[slug]
    return [howto_qa(meta["label"]), *meta["faq_extra"], PRIVACY_QA, OFFICIAL_QA]


def _esc(value: Any) -> str:
    return _html.escape(str(value), quote=True)


def _json_ld(data: Dict[str, Any]) -> str:
    payload = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{payload}\n</script>'


def build_json_ld(slug: str) -> str:
    """JSON-LD da landing page: aplicativo, trilha de navegação e perguntas frequentes."""
    meta = SEO_DOC_PAGES[slug]
    site = get_site_url()
    url = page_url(slug)
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebApplication",
                "@id": f"{url}#app",
                "name": f"VioDigital: {meta['hero_title']}",
                "url": url,
                "description": meta["description"],
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Web, Windows, macOS, Linux",
                "inLanguage": "pt-BR",
                "isAccessibleForFree": True,
                "license": "https://opensource.org/licenses/MIT",
                "sameAs": GITHUB_URL,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "VioDigital", "item": f"{site}/"},
                    {"@type": "ListItem", "position": 2, "name": "Documentos", "item": f"{site}/documentos"},
                    {"@type": "ListItem", "position": 3, "name": meta["short"], "item": url},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in faq_for(slug)
                ],
            },
        ],
    }
    return _json_ld(graph)


def _template_rows(ids: Iterable[int]) -> List[Dict[str, Any]]:
    from viodigital.core.registry import default_templates

    store = default_templates()
    rows = []
    for tpl_id in ids:
        tpl = store.get(tpl_id)
        if tpl is None:
            continue
        rows.append({"id": tpl.id, "name": tpl.name, "owner": tpl.owner, "fields": len(tpl.field_names)})
    return rows


def render_landing_section(slug: str) -> str:
    """Bloco visível (HTML) com conteúdo único da landing page, FAQ e links internos."""
    meta = SEO_DOC_PAGES[slug]
    templates = _template_rows(meta["template_ids"])
    tpl_items = "\n".join(
        f'            <li><span class="tpl-id-badge">#{t["id"]}</span> {_esc(t["name"])} '
        f'<span class="seo-landing-muted">({_esc(t["owner"])}, {t["fields"]} campos)</span></li>'
        for t in templates
    )
    faq_items = "\n".join(
        f'        <details class="seo-accordion">\n'
        f"          <summary>{_esc(q)}</summary>\n"
        f'          <div class="seo-accordion-body"><p>{_esc(a)}</p></div>\n'
        f"        </details>"
        for q, a in faq_for(slug)
    )
    others = "\n".join(
        f'          <a href="/validar-{other}" class="doc-shortcut-link">{_esc(SEO_DOC_PAGES[other]["short"])}</a>'
        for other in LANDING_ORDER
        if other != slug
    )
    return f"""<section class="seo-faq-section seo-landing" id="seo-faq-section" aria-label="Sobre a validação: {_esc(meta['label'])}">
        <div class="seo-landing-block">
          <h2>Como validar {_esc(meta['label'])} no computador</h2>
          <p>{_esc(meta['intro'])}</p>
          <ol class="seo-landing-steps">
            <li><strong>Envie o documento:</strong> arraste o PDF ou a imagem, cole um print com <kbd>Ctrl</kbd>+<kbd>V</kbd> ou use a webcam.</li>
            <li><strong>Aguarde a verificação:</strong> a assinatura digital é conferida no seu navegador, sem upload.</li>
            <li><strong>Confira o selo e copie os campos:</strong> compare os dados com o ato que você está conferindo.</li>
          </ol>
        </div>
        <div class="seo-landing-block">
          <h3>Modelos reconhecidos</h3>
          <ul class="seo-landing-list">
{tpl_items}
          </ul>
          <p><strong>O que aparece:</strong> {_esc(meta['fields'])}</p>
          <p><a href="/documentos" class="seo-landing-link">Ver o catálogo completo de modelos →</a></p>
        </div>
        <h3 class="seo-landing-faq-title">Perguntas frequentes</h3>
{faq_items}
        <div class="seo-landing-block">
          <h3>Outros documentos que o VioDigital valida</h3>
          <nav class="doc-shortcuts-bar" aria-label="Outros validadores">
{others}
          </nav>
        </div>
      </section>"""


def _replace_once(html: str, pattern: str, replacement: str, *, what: str) -> str:
    """Substitui exatamente uma ocorrência de ``pattern``; falha alto se o ``index.html`` mudou."""
    result, count = re.subn(pattern, lambda _m: replacement, html, count=1, flags=re.DOTALL)
    if count != 1:
        raise ValueError(f"index.html não contém o trecho esperado para SEO: {what}")
    return result


def _swap_head(html: str, title: str, description: str, url: str) -> str:
    """Troca título, descrição, canonical, Open Graph e Twitter Card pelos da página."""
    t, d, u = _esc(title), _esc(description), _esc(url)
    replacements = (
        ("<title>", r"<title>.*?</title>", f"<title>{t}</title>"),
        ("meta description", r'<meta name="description" content=".*?">', f'<meta name="description" content="{d}">'),
        ("canonical", r'<link rel="canonical" href=".*?">', f'<link rel="canonical" href="{u}">'),
        ("og:title", r'<meta property="og:title" content=".*?">', f'<meta property="og:title" content="{t}">'),
        ("og:description", r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{d}">'),
        ("og:url", r'<meta property="og:url" content=".*?">', f'<meta property="og:url" content="{u}">'),
        ("twitter:title", r'<meta name="twitter:title" content=".*?">', f'<meta name="twitter:title" content="{t}">'),
        ("twitter:description", r'<meta name="twitter:description" content=".*?">', f'<meta name="twitter:description" content="{d}">'),
    )
    for what, pattern, replacement in replacements:
        html = _replace_once(html, pattern, replacement, what=what)
    return html


def render_seo_page(index_html: str, slug: str) -> str:
    """Gera a landing page ``/validar-{slug}`` a partir do ``index.html``."""
    meta = SEO_DOC_PAGES[slug]
    html = _swap_head(index_html, meta["title"], meta["description"], page_url(slug))

    # A lista genérica de keywords da home não descreve a página (e buscadores a ignoram).
    html = _replace_once(html, r'\s*<meta name="keywords" content=".*?">', "", what="meta keywords")

    # O index.html já tem um único <h1> (o hero); aqui ele ganha a palavra-chave da página.
    html = _replace_once(
        html,
        r'<h1 id="hero-title">.*?</h1>',
        f'<h1 id="hero-title">{_esc(meta["hero_title"])}</h1>',
        what="título do hero",
    )
    html = _replace_once(
        html,
        r'<p class="dropzone-hint" id="hero-subtitle">.*?</p>',
        f'<p class="dropzone-hint" id="hero-subtitle">{_esc(meta["hero_subtitle"])}</p>',
        what="subtítulo do hero",
    )

    # Dados estruturados específicos da página (substituem os da home).
    html = _replace_once(html, r'<script type="application/ld\+json">.*?</script>', build_json_ld(slug), what="JSON-LD")

    # Conteúdo único da página no lugar do FAQ genérico da home.
    return _replace_once(
        html,
        r'<section class="seo-faq-section" id="seo-faq-section".*?</section>',
        render_landing_section(slug),
        what="seção de FAQ",
    )


def render_catalog_rows(templates: List[Dict[str, Any]]) -> str:
    """Linhas ``<tr>`` do catálogo em HTML estático, legíveis por buscadores sem JavaScript."""
    return "\n".join(
        "              <tr>\n"
        f'                <td><span class="tpl-id-badge">#{int(t["id"])}</span></td>\n'
        f'                <td><strong>{_esc(t["name"])}</strong></td>\n'
        f'                <td>{_esc(t.get("owner") or "SERPRO / Gov.br")}</td>\n'
        f'                <td>{int(t["fields_count"])} campos</td>\n'
        "              </tr>"
        for t in templates
    )


def sitemap_entries() -> List[Tuple[str, str]]:
    site = get_site_url()
    entries = [(f"{site}{path}", prio) for path, prio in CORE_PAGES]
    entries += [(page_url(slug), _PRIORITY.get(slug, "0.8")) for slug in LANDING_ORDER]
    return entries
