"""Contratos de SEO: landing pages por documento, JSON-LD, sitemap, catálogo estático e domínio canônico."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from viodigital import seo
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


@pytest.mark.parametrize("bad", ["exemplo.com", "ftp://exemplo.com", "https://exemplo.com/caminho extra", "https://"])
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
