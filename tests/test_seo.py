"""Contratos de SEO: landing pages por documento, JSON-LD, sitemap, catálogo estático e domínio canônico."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from viodigital import seo, seo_content
from viodigital.api.app import app
from viodigital.build_static import build, generate_robots_txt, generate_sitemap_xml, get_templates_catalog_data
from viodigital.seo import LANDING_ORDER, SEO_DOC_PAGES, faq_for, render_seo_page

WEB_DIR = Path(__file__).resolve().parents[1] / "src" / "viodigital" / "web"
INDEX_HTML = (WEB_DIR / "index.html").read_text(encoding="utf-8")
JSON_LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)


def _graph(page_html: str) -> list[dict]:
    blocks = JSON_LD_RE.findall(page_html)
    assert len(blocks) == 1, "cada página deve ter um único bloco JSON-LD"
    return json.loads(blocks[0])["@graph"]


def test_every_new_document_family_has_a_landing_page():
    expected = {
        "crlv", "cnh", "atpv", "cin", "tie-marinha",
        "craf", "conselhos", "funcional", "atestado", "estudantil", "estacionamento",
    }
    assert expected <= set(SEO_DOC_PAGES)


@pytest.mark.parametrize("slug", LANDING_ORDER)
def test_landing_metadata_is_unique_and_within_search_limits(slug: str):
    meta = SEO_DOC_PAGES[slug]
    assert len(meta["title"]) <= 70
    assert 110 <= len(meta["description"]) <= 160
    assert "Oficial" not in meta["title"] and "Oficial" not in meta["hero_title"]
    assert meta["title"].endswith("| VioDigital")


def test_titles_and_descriptions_are_unique_across_pages():
    titles = [m["title"] for m in SEO_DOC_PAGES.values()]
    descriptions = [m["description"] for m in SEO_DOC_PAGES.values()]
    assert len(set(titles)) == len(titles)
    assert len(set(descriptions)) == len(descriptions)


@pytest.mark.parametrize("slug", LANDING_ORDER)
def test_landing_templates_exist_in_catalog(slug: str):
    catalog_ids = {t["id"] for t in get_templates_catalog_data()["templates"]}
    assert set(SEO_DOC_PAGES[slug]["template_ids"]) <= catalog_ids


@pytest.mark.parametrize("slug", LANDING_ORDER)
def test_rendered_landing_page_has_single_h1_canonical_and_unique_content(slug: str):
    page = render_seo_page(INDEX_HTML, slug)
    meta = SEO_DOC_PAGES[slug]

    assert page.count("<h1") == 1
    assert f'<h1 id="hero-title">{html.escape(meta["hero_title"], quote=True)}</h1>' in page
    assert f'<link rel="canonical" href="https://vioweb.vercel.app/validar-{slug}">' in page
    assert f'<meta property="og:url" content="https://vioweb.vercel.app/validar-{slug}">' in page
    assert html.escape(meta["title"], quote=True) in page
    assert 'id="seo-landing"' not in page  # a seção reaproveita o id do FAQ da home, sem duplicá-lo
    assert page.count('id="seo-faq-section"') == 1
    assert "Perguntas frequentes" in page
    assert "Modelos reconhecidos" in page


@pytest.mark.parametrize("slug", LANDING_ORDER)
def test_json_ld_is_valid_and_matches_visible_faq(slug: str):
    page = render_seo_page(INDEX_HTML, slug)
    graph = _graph(page)
    types = {node["@type"] for node in graph}
    assert {"WebApplication", "BreadcrumbList", "FAQPage"} <= types

    app_node = next(n for n in graph if n["@type"] == "WebApplication")
    assert app_node["url"] == f"https://vioweb.vercel.app/validar-{slug}"
    assert app_node["isAccessibleForFree"] is True

    faq_node = next(n for n in graph if n["@type"] == "FAQPage")
    assert len(faq_node["mainEntity"]) == len(faq_for(slug)) >= 4
    for question in faq_node["mainEntity"]:
        # FAQPage só é válido quando o texto também está visível na página.
        assert html.escape(question["name"], quote=True) in page
        assert html.escape(question["acceptedAnswer"]["text"], quote=True) in page

    crumbs = next(n for n in graph if n["@type"] == "BreadcrumbList")["itemListElement"]
    assert [c["position"] for c in crumbs] == [1, 2, 3]


@pytest.mark.parametrize("slug", LANDING_ORDER)
def test_every_landing_page_links_to_every_other_landing_page(slug: str):
    page = render_seo_page(INDEX_HTML, slug)
    for other in LANDING_ORDER:
        if other != slug:
            assert f'href="/validar-{other}"' in page


def test_home_and_catalog_link_to_every_landing_page():
    docs = (WEB_DIR / "documentos.html").read_text(encoding="utf-8")
    for slug in LANDING_ORDER:
        assert f'href="/validar-{slug}"' in INDEX_HTML
        assert f'href="/validar-{slug}"' in docs


def test_home_json_ld_describes_site_and_app():
    graph = _graph(INDEX_HTML)
    assert {n["@type"] for n in graph} >= {"WebSite", "WebApplication"}
    app_node = next(n for n in graph if n["@type"] == "WebApplication")
    assert app_node["inLanguage"] == "pt-BR"
    assert app_node["featureList"]


def test_catalog_page_declares_collection_breadcrumbs_and_item_list():
    docs = (WEB_DIR / "documentos.html").read_text(encoding="utf-8")
    graph = _graph(docs)
    assert {n["@type"] for n in graph} >= {"CollectionPage", "BreadcrumbList", "ItemList"}
    item_list = next(n for n in graph if n["@type"] == "ItemList")
    assert len(item_list["itemListElement"]) == len(LANDING_ORDER)


def test_sitemap_robots_and_llms_list_every_landing_page():
    sitemap = generate_sitemap_xml()
    llms = (WEB_DIR / "llms.txt").read_text(encoding="utf-8")
    for slug in LANDING_ORDER:
        assert f"<loc>https://vioweb.vercel.app/validar-{slug}</loc>" in sitemap
        assert f"https://vioweb.vercel.app/validar-{slug}" in llms
    assert "Sitemap: https://vioweb.vercel.app/sitemap.xml" in generate_robots_txt()


def test_fastapi_serves_every_landing_page_and_404s_unknown_slug():
    client = TestClient(app)
    for slug in LANDING_ORDER:
        response = client.get(f"/validar-{slug}")
        assert response.status_code == 200
        assert response.text.count("<h1") == 1
        assert f'href="https://vioweb.vercel.app/validar-{slug}"' in response.text
    assert client.get("/validar-inexistente").status_code == 404


def test_static_build_renders_catalog_rows_and_landing_pages(tmp_path: Path):
    dist = build(tmp_path / "dist")
    catalog = get_templates_catalog_data()

    docs = (dist / "documentos.html").read_text(encoding="utf-8")
    tbody = re.search(r'<tbody id="templates-tbody">(.*?)</tbody>', docs, re.DOTALL)
    assert tbody, "tabela do catálogo ausente"
    assert tbody.group(1).count("<tr>") == catalog["total_templates"]
    assert "Carregando catálogo" not in tbody.group(1)
    assert "CRAF-EXERCITO" in tbody.group(1)

    for slug in SEO_DOC_PAGES:
        assert (dist / f"validar-{slug}.html").exists()
        assert (dist / f"validar-{slug}" / "index.html").exists()


def test_site_url_override_rewrites_every_absolute_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("VIODIGITAL_SITE_URL", "https://exemplo.test/")
    assert seo.get_site_url() == "https://exemplo.test"

    dist = build(tmp_path / "dist")
    for path in dist.rglob("*"):
        if path.is_file() and path.suffix in {".html", ".txt", ".xml"} and "vendor" not in path.parts:
            assert "vioweb.vercel.app" not in path.read_text(encoding="utf-8"), path.name

    crlv = (dist / "validar-crlv.html").read_text(encoding="utf-8")
    assert '<link rel="canonical" href="https://exemplo.test/validar-crlv">' in crlv
    assert "https://exemplo.test/static/og-banner.png" in crlv
    assert "https://exemplo.test/validar-craf" in (dist / "sitemap.xml").read_text(encoding="utf-8")
    assert "Sitemap: https://exemplo.test/sitemap.xml" in (dist / "robots.txt").read_text(encoding="utf-8")


def test_landing_copy_never_claims_to_be_official_or_uses_real_data():
    for slug in LANDING_ORDER:
        page = render_seo_page(INDEX_HTML, slug)
        assert "Validador Oficial" not in page
        # a cópia explica que o projeto é independente (reforça o aviso de não afiliação)
        assert "projeto independente" in page


@pytest.mark.parametrize(
    "bad",
    [
        "exemplo.com",
        "ftp://exemplo.com",
        "https://exemplo.com/caminho extra",
        "https://",
        "https://example.org?preview=1",
        "https://example.org#secao",
        "https://example.org/caminho",
        "https://usuario:senha@example.org",
        "https://example.org:porta",
        "https://-invalido.org",
    ],
)
def test_invalid_site_url_is_rejected(monkeypatch: pytest.MonkeyPatch, bad: str):
    monkeypatch.setenv("VIODIGITAL_SITE_URL", bad)
    with pytest.raises(ValueError, match="VIODIGITAL_SITE_URL"):
        seo.get_site_url()


def test_render_fails_loudly_when_index_html_loses_an_expected_block():
    broken = INDEX_HTML.replace('<h1 id="hero-title">', '<h1 id="outro">', 1)
    with pytest.raises(ValueError, match="título do hero"):
        render_seo_page(broken, "crlv")


def test_landing_pages_do_not_inherit_generic_keywords_and_share_og_image_metadata():
    page = render_seo_page(INDEX_HTML, "craf")
    assert 'name="keywords"' not in page
    assert 'property="og:image:width" content="1200"' in page
    assert 'property="og:image:alt"' in page


def test_home_has_a_single_keyword_h1_and_neutral_brand_element():
    assert INDEX_HTML.count("<h1") == 1
    assert '<div class="brand-name">VIODIGITAL</div>' in INDEX_HTML
    hero = re.search(r'<h1 id="hero-title">(.*?)</h1>', INDEX_HTML, re.DOTALL)
    assert hero and "Gratuito" in hero.group(1) and "QR Code" in hero.group(1)
    assert "Oficiais" not in hero.group(1)


@pytest.mark.parametrize("raw, expected", [
    ("https://exemplo.test", "https://exemplo.test"),
    ("https://exemplo.test/", "https://exemplo.test"),
    ("  https://Exemplo.TEST/  ", "https://exemplo.test"),
    ("http://localhost:8000", "http://localhost:8000"),
])
def test_valid_site_origins_are_normalized(monkeypatch: pytest.MonkeyPatch, raw: str, expected: str):
    monkeypatch.setenv("VIODIGITAL_SITE_URL", raw)
    assert seo.get_site_url() == expected


def test_apply_site_url_replaces_only_references_to_the_default_domain(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("VIODIGITAL_SITE_URL", "https://exemplo.test")
    text = (
        "https://vioweb.vercel.app/x vioweb.vercel.app. docs.vioweb.vercel.app "
        "https://docs.vioweb.vercel.app vioweb.vercel.app.outro.com"
    )
    assert seo.apply_site_url(text) == (
        "https://exemplo.test/x exemplo.test. docs.vioweb.vercel.app "
        "https://docs.vioweb.vercel.app vioweb.vercel.app.outro.com"
    )


def test_site_url_containing_the_default_host_is_not_duplicated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("VIODIGITAL_SITE_URL", "https://docs.vioweb.vercel.app")
    dist = build(tmp_path / "dist")

    checked = 0
    for path in dist.rglob("*"):
        if path.is_file() and path.suffix in {".html", ".txt", ".xml"} and "vendor" not in path.parts:
            content = path.read_text(encoding="utf-8")
            assert "docs.docs." not in content, path.name
            # toda ocorrência do host padrão aparece apenas como parte de docs.vioweb.vercel.app
            assert not re.search(r"(?<!docs\.)vioweb\.vercel\.app", content), path.name
            checked += 1
    assert checked > 10

    crlv = (dist / "validar-crlv.html").read_text(encoding="utf-8")
    assert '<link rel="canonical" href="https://docs.vioweb.vercel.app/validar-crlv">' in crlv
    assert '<meta property="og:url" content="https://docs.vioweb.vercel.app/validar-crlv">' in crlv
    assert "https://docs.vioweb.vercel.app/static/og-banner.png" in crlv
    assert "https://docs.vioweb.vercel.app/validar-craf" in (dist / "sitemap.xml").read_text(encoding="utf-8")
    assert "Sitemap: https://docs.vioweb.vercel.app/sitemap.xml" in (dist / "robots.txt").read_text(encoding="utf-8")
    assert "https://docs.vioweb.vercel.app/validar-crlv" in (dist / "llms.txt").read_text(encoding="utf-8")


def test_query_string_origin_fails_the_build_instead_of_generating_broken_urls(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("VIODIGITAL_SITE_URL", "https://example.org?preview=1")
    with pytest.raises(ValueError, match="VIODIGITAL_SITE_URL"):
        build(tmp_path / "dist")


def test_faq_does_not_claim_the_whole_document_is_verified():
    for slug in LANDING_ORDER:
        answers = " ".join(answer for _question, answer in faq_for(slug))
        assert "integridade do documento" not in answers
        assert "o documento foi emitido pelo órgão" not in answers
    for shared in (seo_content.SITUACAO_VEICULO, seo_content.SITUACAO_GENERICA):
        assert "QR Code" in shared[1] and "compare" in shared[1]


def test_json_ld_faq_matches_the_corrected_visible_text():
    page = render_seo_page(INDEX_HTML, "crlv")
    faq = next(n for n in _graph(page) if n["@type"] == "FAQPage")
    answers = " ".join(q["acceptedAnswer"]["text"] for q in faq["mainEntity"])
    assert "dados contidos no QR Code" in answers
    assert "compare os campos extraídos" in answers


def test_test_document_instruction_matches_the_real_badge_text():
    docs = (WEB_DIR / "documentos.html").read_text(encoding="utf-8")
    app_js = (WEB_DIR / "static" / "app.js").read_text(encoding="utf-8")
    badge = "Assinatura Inválida / Não Autêntico"
    assert badge in app_js
    assert f"<strong>{badge}</strong>" in docs
    assert "NÃO CONFERE</strong>" not in docs


def test_api_page_only_promises_what_exists():
    page = (WEB_DIR / "api.html").read_text(encoding="utf-8")
    # o site público é estático: não há /api nem /docs nele
    assert "curl -X POST https://vioweb.vercel.app/api" not in page
    assert "curl -X POST http://127.0.0.1:8000/api/documents/verify" in page
    assert 'href="/docs"' not in page
    # sem chave de API nem rate-limit implementados no código
    assert "chave de API dedicada" not in page and "rate-limit corporativo" not in page
    # posicionamento: integração self-hosted; serviço gerenciado só sob consulta
    assert "<h1>Integração e API Self-Hosted do VioDigital</h1>" in page
    assert "API Cloud Gerenciada" not in page and "Parceria B2B" not in page.title()
    assert "não existe hoje" in page and "sob consulta" in page.lower()


def test_header_badge_does_not_suggest_affiliation_with_serpro_or_senatran():
    for page in ("index", "documentos", "apoiar", "api", "404"):
        html_text = (WEB_DIR / f"{page}.html").read_text(encoding="utf-8")
        assert '<span class="brand-tag">GRATUITO · MIT</span>' in html_text, page
        assert "SERPRO / SENATRAN</span>" not in html_text, page


def test_pages_do_not_claim_certification_or_unverifiable_comparisons():
    for page in ("index", "documentos", "apoiar", "privacidade"):
        text = (WEB_DIR / f"{page}.html").read_text(encoding="utf-8")
        assert "CNJ Compliant" not in text, page
        assert "rigorosamente à Lei Geral" not in text, page
        assert "mensalidades caras" not in text, page
        assert "vioweb.vercel.app)" not in text, page


def test_api_page_install_and_docker_example_are_runnable_today():
    page = (WEB_DIR / "api.html").read_text(encoding="utf-8")
    assert 'pip install "viodigital[vision]"' not in page  # PyPI ainda não publicado
    assert 'pip install ".[server,vision]"' in page
    assert "docker compose up --build -d" in page and "/api/health" in page
    compose = (Path(__file__).resolve().parent.parent / "docker-compose.yml").read_text(encoding="utf-8")
    assert '"127.0.0.1:8000:8000"' in compose
