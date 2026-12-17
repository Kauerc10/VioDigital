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

DEFAULT_SITE_URL = "https://vioweb.vercel.app"
GITHUB_URL = "https://github.com/Kauerc10/VioDigital"
BRAND_SUFFIX = "VioDigital"

# Páginas de produto (além das landing pages) que entram no sitemap: (caminho, prioridade).
CORE_PAGES: Tuple[Tuple[str, str], ...] = (
    ("/", "1.0"),
    ("/documentos", "0.9"),
    ("/privacidade", "0.8"),
    ("/apoiar", "0.6"),
    ("/api-comercial", "0.6"),
)

_PRIVACY_QA = (
    "O VioDigital envia o documento para algum servidor?",
    "Não. A leitura do QR Code e a verificação da assinatura digital acontecem no seu próprio navegador, "
    "via WebAssembly, sem upload de arquivos. Você pode conferir na aba Rede do navegador (F12) ou usar o "
    "site com a internet desligada depois do primeiro carregamento.",
)

_OFFICIAL_QA = (
    "O VioDigital é um serviço oficial do governo?",
    "Não. É um projeto independente, gratuito e de código aberto (licença MIT), sem vínculo com o Serpro, "
    "a SENATRAN, os DETRANs ou qualquer órgão emissor. Ele apenas confere a assinatura digital do QR Code "
    "usando as chaves públicas oficiais.",
)

_SITUACAO_VEICULO = (
    "A validação mostra restrições ou a situação atual do veículo?",
    "Não. O QR Code prova que o documento foi emitido pelo órgão oficial e não foi alterado desde a emissão. "
    "Restrições posteriores (como bloqueio judicial, alienação ou comunicação de venda) exigem consulta "
    "às bases do DETRAN quando o ato exigir.",
)

_SITUACAO_GENERICA = (
    "A validação mostra se o documento continua válido hoje?",
    "Ela comprova a autenticidade e a integridade do documento no momento da emissão. Mudanças posteriores, "
    "como suspensão, baixa ou revogação, só constam no órgão emissor e precisam ser consultadas lá.",
)


def _howto_qa(label: str) -> Tuple[str, str]:
    return (
        f"Como validar {label} no computador, sem usar o celular?",
        "Abra o VioDigital e arraste o PDF ou a imagem do documento, cole um print com Ctrl+V ou aponte o "
        "documento impresso para a webcam. O selo de autenticidade e os campos aparecem em segundos, com "
        "botão de copiar em cada campo.",
    )


SEO_DOC_PAGES: Dict[str, Dict[str, Any]] = {
    "crlv": {
        "label": "CRLV-e e CRV-e",
        "short": "CRLV-e Digital",
        "title": "Validar CRLV-e e CRV-e no PC (grátis e offline) | VioDigital",
        "description": "Valide o QR Code do CRLV-e e do CRV-e no computador, por PDF, Ctrl+V ou webcam. Grátis, offline e sem enviar dados. Confira placa, RENAVAM e chassi.",
        "hero_title": "Validador Gratuito de CRLV-e Digital e CRV-e RENAVE",
        "hero_subtitle": "Arraste o PDF do CRLV-e recebido no WhatsApp, cole um print (Ctrl+V) ou aponte o documento impresso para a webcam para validar a assinatura Serpro/SENATRAN e copiar Placa, RENAVAM, Chassi e CPF/CNPJ.",
        "intro": "O CRLV-e (Certificado de Registro e Licenciamento de Veículo Eletrônico) e o CRV-e RENAVE trazem um QR Code assinado digitalmente. O VioDigital confere essa assinatura no seu computador e já formata placa (Mercosul ou antiga), RENAVAM, chassi e proprietário para você copiar.",
        "template_ids": [10, 12, 62, 70, 24],
        "fields": "Placa, RENAVAM, chassi, proprietário, CPF/CNPJ, marca/modelo, ano e demais campos do modelo, com máscaras de formatação e botão de copiar.",
        "faq_extra": [
            (
                "Funciona com CRLV-e em PDF recebido no WhatsApp ou e-mail?",
                "Sim. Arraste o PDF para o validador. Se a página tiver outros QR Codes (como o selo digital do "
                "Tribunal de Justiça ou um QR de pagamento PIX), o VioDigital prioriza o QR Code VIO do documento.",
            ),
            _SITUACAO_VEICULO,
        ],
    },
    "cnh": {
        "label": "CNH Digital",
        "short": "CNH (com Foto)",
        "title": "Validar QR Code da CNH Digital no PC, com foto | VioDigital",
        "description": "Confira a autenticidade da CNH Digital e física no PC: assinatura SENATRAN, foto 3x4 e dados do condutor. Grátis, offline e sem upload de documentos.",
        "hero_title": "Validador de CNH Digital e Física (Com Fotografia Biométrica)",
        "hero_subtitle": "Confira a autenticidade da Carteira Nacional de Habilitação pelo computador, visualize a fotografia biométrica 3x4 assinada pelo Serpro e copie CPF, Registro, RENACH, Filiação e Validade em 1 clique.",
        "intro": "O QR Code da CNH Digital e da CNH física carrega os dados do condutor e a fotografia biométrica, tudo assinado pelo Serpro/SENATRAN. O VioDigital valida a assinatura e mostra a foto 3x4 e os campos sem precisar do aplicativo no celular.",
        "template_ids": [2, 4, 83],
        "fields": "CPF, número de registro, RENACH, filiação, categoria, validade e a fotografia biométrica 3x4 (decodificada no navegador).",
        "faq_extra": [
            (
                "A foto da CNH aparece na validação?",
                "Sim. Quando o QR Code traz a fotografia biométrica, ela é decodificada no próprio navegador e "
                "exibida ao lado dos dados, para conferência visual com o portador.",
            ),
            _SITUACAO_GENERICA,
        ],
    },
    "atpv": {
        "label": "ATPV-e",
        "short": "ATPV-e (Venda)",
        "title": "Validar ATPV-e no computador para cartório | VioDigital",
        "description": "Valide a ATPV-e no computador antes do reconhecimento de firma: vendedor, comprador, placa, chassi, valor e hodômetro. Grátis e 100% offline.",
        "hero_title": "Validador Notarial de ATPV-e (Intenção de Venda)",
        "hero_subtitle": "Conferência instantânea de ATPV-e para reconhecimento de firma em cartório: valida o QR Code VIO mesmo em páginas com Selo Digital do TJ e extrai Vendedor, Comprador, Placa, Chassi, Valor e Hodômetro.",
        "intro": "A ATPV-e (Autorização para Transferência de Propriedade de Veículo) é o documento de intenção de venda usado no reconhecimento de firma. O VioDigital confere a assinatura do QR Code e extrai os dados do vendedor, do comprador e do veículo para você comparar com o ato.",
        "template_ids": [43],
        "fields": "Vendedor, comprador, placa, chassi, RENAVAM, valor da venda, hodômetro e demais campos da autorização.",
        "faq_extra": [
            (
                "Funciona em página com selo digital do cartório ou QR de taxa?",
                "Sim. Quando a folha tem mais de um QR Code (selo do Tribunal de Justiça, QR PIX de taxa estadual), "
                "o VioDigital escolhe automaticamente o envelope criptográfico VIO da ATPV-e.",
            ),
            _SITUACAO_VEICULO,
        ],
    },
    "cin": {
        "label": "CIN / Novo RG",
        "short": "CIN / Novo RG",
        "title": "Validar CIN, Novo RG, RG Digital e DNI pelo QR Code | VioDigital",
        "description": "Verifique o QR Code da CIN (Novo RG), RG Digital e DNI com assinatura ICP-Brasil, direto no navegador. Grátis, offline e sem enviar seus dados.",
        "hero_title": "Validador de CIN (Carteira de Identidade Nacional / Novo RG)",
        "hero_subtitle": "Verifique a assinatura digital ICP-Brasil (ES512) do QR Code da nova Carteira de Identidade Nacional, RG Digital Estadual e DNI diretamente pelo navegador ou webcam.",
        "intro": "O QR Code da Carteira de Identidade Nacional (CIN, o Novo RG) usa um token JWS assinado com ES512 pela cadeia ICP-Brasil. O VioDigital confere essa assinatura offline e também lê o RG Digital estadual e o DNI.",
        "template_ids": [91, 92, 8, 9, 73],
        "fields": "Os campos que o QR Code traz, conforme o documento (de 8 a 15 nos modelos de RG Digital e DNI), como nome, CPF, data de nascimento e filiação.",
        "faq_extra": [
            (
                "Quais documentos de identidade civil o VioDigital lê?",
                "A CIN (Novo RG, token JWS ES512 da ICP-Brasil), o RG Digital estadual e o DNI (Documento Nacional "
                "de Identidade), além de modelos funcionais e profissionais listados no catálogo.",
            ),
            _SITUACAO_GENERICA,
        ],
    },
    "tie-marinha": {
        "label": "TIE e CHA da Marinha",
        "short": "TIE / Marinha",
        "title": "Validar TIE e CHA da Marinha (QR Code VIO) | VioDigital",
        "description": "Valide o TIE (Título de Inscrição de Embarcação) e a CHA da Marinha pelo QR Code VIO. Grátis, offline, para cartórios e despachantes náuticos.",
        "hero_title": "Validador de TIE (Embarcações) e CHA da Marinha do Brasil",
        "hero_subtitle": "Ideal para cartórios litorâneos e despachantes marítimos: valide a autenticidade do Título de Inscrição de Embarcação (TIE PF/PJ) e Carteira de Arrais/Motonauta (CHA) extraindo todos os 34 campos oficiais.",
        "intro": "O TIE (Título de Inscrição de Embarcação) e a CHA (Carteira de Habilitação de Amador e Motonauta) são emitidos pela Marinha do Brasil com QR Code VIO. O VioDigital confere a assinatura e mostra todos os campos, útil em escrituras e transferências náuticas.",
        "template_ids": [116, 118, 97, 104, 110],
        "fields": "Todos os campos do modelo (o TIE traz 34), como proprietário, nome da embarcação, número de inscrição e características.",
        "faq_extra": [
            (
                "Serve para escrituras e transferências de embarcações?",
                "O VioDigital confere a autenticidade do TIE e da CHA e organiza os dados para conferência. A decisão "
                "sobre o ato notarial continua sendo do cartório e pode exigir consulta à Capitania dos Portos.",
            ),
            _SITUACAO_GENERICA,
        ],
    },
    "craf": {
        "label": "CRAF e Guia de Tráfego",
        "short": "CRAF / Exército",
        "title": "Validar CRAF e Guia de Tráfego do Exército (QR Code) | VioDigital",
        "description": "Valide o QR Code do CRAF e da Guia de Tráfego do Exército (SFPC) no computador. Assinatura conferida offline, grátis e sem enviar documentos.",
        "hero_title": "Validador de CRAF e Guia de Tráfego do Exército (SFPC)",
        "hero_subtitle": "Confira a autenticidade do Certificado de Registro de Arma de Fogo (CRAF) e da Guia de Tráfego emitidos pelo Exército, direto no navegador, sem enviar o documento a nenhum servidor.",
        "intro": "O CRAF (Certificado de Registro de Arma de Fogo) e a Guia de Tráfego do Exército trazem QR Code VIO assinado. O VioDigital confere a assinatura offline e exibe os campos do documento para conferência em cartórios, despachantes e empresas de segurança.",
        "template_ids": [52, 53],
        "fields": "Todos os campos do modelo (17 no CRAF e 34 na Guia de Tráfego), como dados do titular, da arma e do registro.",
        "faq_extra": [
            (
                "O VioDigital consulta o SINARM ou o Exército?",
                "Não. Ele não faz nenhuma consulta externa: só verifica se a assinatura do QR Code confere com as "
                "chaves públicas oficiais. Situação posterior do registro precisa ser consultada no órgão competente.",
            ),
            _SITUACAO_GENERICA,
        ],
    },
    "conselhos": {
        "label": "carteira de conselho profissional",
        "short": "CREA / CRA / CREF",
        "title": "Validar carteira CREA, CRA, CREF e CREFITO pelo QR Code | VioDigital",
        "description": "Valide carteiras profissionais de CREA, CRA, CREF, CREFITO, CFN e outros conselhos pelo QR Code. Grátis, offline e direto no navegador.",
        "hero_title": "Validador de Carteiras de Conselhos Profissionais (CREA, CRA, CREF, CREFITO)",
        "hero_subtitle": "Confira a autenticidade da identidade profissional digital de conselhos como CREA, CRA, CREF, CREFITO, COFFITO, CFN e CONFERP, direto no navegador e sem enviar o documento.",
        "intro": "Dezenas de conselhos regionais emitem identidade profissional com QR Code VIO assinado. O VioDigital reconhece os modelos cadastrados, confere a assinatura e mostra os campos do profissional para conferência.",
        "template_ids": [75, 81, 101, 63, 111, 132, 28, 98, 131, 54],
        "fields": "Todos os campos do modelo (de 12 a 25, conforme o conselho), como nome, número de registro e validade.",
        "faq_extra": [
            (
                "Meu conselho regional está na lista?",
                "O catálogo reconhece os modelos de vários conselhos e regionais (por exemplo CREA de diversos estados, "
                "CRA-SC, CRA-SP, CREF, CREFITO e COFFITO). Consulte a página de documentos para ver todos os modelos.",
            ),
            _SITUACAO_GENERICA,
        ],
    },
    "funcional": {
        "label": "identidade funcional, militar e policial",
        "short": "Funcional / Militar",
        "title": "Validar identidade funcional, militar e policial pelo QR | VioDigital",
        "description": "Valide identidades funcionais, militares e policiais (Exército, FAB, MP, Defensoria, Judiciário) pelo QR Code. Grátis e offline, sem upload.",
        "hero_title": "Validador de Identidades Funcionais, Militares e Policiais",
        "hero_subtitle": "Valide carteiras funcionais digitais do Exército, FAB, polícias, guardas municipais, Ministério Público, Defensoria, Judiciário e órgãos públicos, direto no navegador e sem enviar o documento.",
        "intro": "Órgãos públicos de todo o país emitem identidade funcional com QR Code VIO assinado: forças armadas, polícias, Ministério Público, Defensoria, tribunais e prefeituras. O VioDigital confere a assinatura e mostra os campos do servidor.",
        "template_ids": [108, 79, 107, 86, 142, 127, 183, 117],
        "fields": "Todos os campos do modelo (de 5 a 20, conforme o órgão), como nome, matrícula, cargo e validade.",
        "faq_extra": [
            (
                "Quais órgãos estão cobertos?",
                "Exército, FAB, PM-DF, guardas municipais, Senado, Ministério Público e Defensorias estaduais, "
                "tribunais e prefeituras, entre outros. A lista completa de modelos está na página de documentos.",
            ),
            _SITUACAO_GENERICA,
        ],
    },
    "atestado": {
        "label": "Atestado Médico Digital",
        "short": "Atestado Médico",
        "title": "Validar Atestado Médico Digital do Ministério da Saúde | VioDigital",
        "description": "Valide o QR Code do Atestado Médico Digital do Ministério da Saúde no PC. Confere a assinatura offline, sem enviar o documento a nenhum servidor.",
        "hero_title": "Validador de Atestado Médico Digital (Ministério da Saúde)",
        "hero_subtitle": "Confira se o QR Code do Atestado Médico Digital foi realmente emitido pelo sistema do Ministério da Saúde e não foi alterado, direto no navegador e sem enviar o documento.",
        "intro": "O Atestado Médico Digital do Ministério da Saúde traz QR Code com assinatura digital. O VioDigital confere essa assinatura offline e exibe os campos do atestado, o que ajuda RH, escolas e empresas a identificar documentos adulterados.",
        "template_ids": [31],
        "fields": "Os 11 campos do modelo do atestado, exibidos como constam no QR Code.",
        "faq_extra": [
            (
                "O VioDigital avalia o conteúdo médico do atestado?",
                "Não. Ele só comprova que o atestado foi emitido pelo sistema oficial e não foi modificado. Dúvidas "
                "sobre o conteúdo ou sobre o profissional que emitiu devem ser tratadas com o emissor.",
            ),
            _SITUACAO_GENERICA,
        ],
    },
    "estudantil": {
        "label": "Identidade Estudantil",
        "short": "Identidade Estudantil",
        "title": "Validar Identidade Estudantil Digital (MEC) pelo QR Code | VioDigital",
        "description": "Valide a Identidade Estudantil Digital (MEC) e carteiras de estudante de conselhos pelo QR Code. Grátis, offline e sem upload do documento.",
        "hero_title": "Validador de Identidade Estudantil Digital (MEC)",
        "hero_subtitle": "Confira a autenticidade da Identidade Estudantil Digital do MEC e de carteiras de estudante de conselhos profissionais pelo QR Code, direto no navegador.",
        "intro": "A Identidade Estudantil do MEC e algumas carteiras de estudante de conselhos (como o CRA) usam QR Code VIO assinado. O VioDigital confere a assinatura offline e mostra os campos do estudante.",
        "template_ids": [23, 27, 112],
        "fields": "Todos os campos do modelo (de 3 a 20, conforme o emissor), exibidos como constam no QR Code.",
        "faq_extra": [
            (
                "Serve para conferir meia-entrada?",
                "O VioDigital confere a autenticidade do documento estudantil digital. A regra de meia-entrada e a "
                "validade para cada estabelecimento seguem a política de quem concede o benefício.",
            ),
            _SITUACAO_GENERICA,
        ],
    },
    "estacionamento": {
        "label": "Credencial de Estacionamento",
        "short": "Estacionamento Idoso/PcD",
        "title": "Validar Credencial de Estacionamento (idoso e PcD) | VioDigital",
        "description": "Valide a Credencial de Estacionamento (idoso e PcD) da SENATRAN pelo QR Code no computador. Grátis, offline e sem enviar seus dados.",
        "hero_title": "Validador de Credencial de Estacionamento (Idoso e PcD)",
        "hero_subtitle": "Confira a autenticidade da Credencial de Estacionamento para idosos e pessoas com deficiência emitida com QR Code VIO, direto no navegador e sem enviar o documento.",
        "intro": "A Credencial de Estacionamento para idosos e pessoas com deficiência traz QR Code VIO assinado pela SENATRAN. O VioDigital confere a assinatura offline e exibe os campos da credencial.",
        "template_ids": [95, 162],
        "fields": "Os campos do modelo (7 no modelo 95 e 4 no modelo 162), exibidos como constam no QR Code.",
        "faq_extra": [
            (
                "Quem pode usar o VioDigital para conferir a credencial?",
                "Qualquer pessoa ou órgão: agentes de fiscalização, condomínios, shoppings e o próprio titular. "
                "É gratuito, não exige cadastro e não envia o documento a servidores.",
            ),
            _SITUACAO_GENERICA,
        ],
    },
}

# Ordem estável para sitemap e links internos.
LANDING_ORDER: Tuple[str, ...] = tuple(SEO_DOC_PAGES.keys())
_PRIORITY = {"crlv": "0.9", "cnh": "0.9", "atpv": "0.9", "cin": "0.9"}


def get_site_url() -> str:
    """URL canônica do site (sem barra final), configurável por VIODIGITAL_SITE_URL."""
    return os.environ.get("VIODIGITAL_SITE_URL", DEFAULT_SITE_URL).strip().rstrip("/") or DEFAULT_SITE_URL


def apply_site_url(text: str) -> str:
    """Reescreve o domínio padrão pelo domínio configurado (no-op quando iguais)."""
    site = get_site_url()
    if site == DEFAULT_SITE_URL:
        return text
    default_host = DEFAULT_SITE_URL.split("://", 1)[1]
    site_host = site.split("://", 1)[1] if "://" in site else site
    # URLs absolutas primeiro; depois o host puro que aparece em textos e badges.
    return text.replace(DEFAULT_SITE_URL, site).replace(default_host, site_host)


def page_url(slug: str) -> str:
    return f"{get_site_url()}/validar-{slug}"


def faq_for(slug: str) -> List[Tuple[str, str]]:
    meta = SEO_DOC_PAGES[slug]
    return [_howto_qa(meta["label"]), *meta["faq_extra"], _PRIVACY_QA, _OFFICIAL_QA]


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
    by_id = getattr(store, "_by_id", {})
    rows = []
    for tpl_id in ids:
        tpl = by_id.get(tpl_id)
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
          <p><a href="/documentos" style="color:var(--primary); font-weight:600;">Ver o catálogo completo de modelos →</a></p>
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


def _swap_head(html: str, title: str, description: str, url: str) -> str:
    def sub(pattern: str, repl: str, text: str) -> str:
        return re.sub(pattern, lambda _m: repl, text, flags=re.DOTALL)

    t, d, u = _esc(title), _esc(description), _esc(url)
    html = sub(r"<title>.*?</title>", f"<title>{t}</title>", html)
    html = sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{d}">', html)
    html = sub(r'<link rel="canonical" href=".*?">', f'<link rel="canonical" href="{u}">', html)
    html = sub(r'<meta property="og:title" content=".*?">', f'<meta property="og:title" content="{t}">', html)
    html = sub(r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{d}">', html)
    html = sub(r'<meta property="og:url" content=".*?">', f'<meta property="og:url" content="{u}">', html)
    html = sub(r'<meta name="twitter:title" content=".*?">', f'<meta name="twitter:title" content="{t}">', html)
    html = sub(r'<meta name="twitter:description" content=".*?">', f'<meta name="twitter:description" content="{d}">', html)
    return html


def render_seo_page(index_html: str, slug: str, meta: Dict[str, Any] | None = None) -> str:
    """Gera a landing page ``/validar-{slug}`` a partir do ``index.html``."""
    meta = meta or SEO_DOC_PAGES[slug]
    html = _swap_head(index_html, meta["title"], meta["description"], page_url(slug))

    # Um único <h1> por página, com a palavra-chave (a marca vira um elemento neutro).
    html = html.replace("<h1>VIODIGITAL</h1>", '<div class="brand-name">VIODIGITAL</div>', 1)
    html = html.replace(
        '<h2 id="hero-title">Validação de Documentos Oficiais</h2>',
        f'<h1 id="hero-title">{_esc(meta["hero_title"])}</h1>',
        1,
    )
    html = re.sub(
        r'<p class="dropzone-hint" id="hero-subtitle">.*?</p>',
        lambda _m: f'<p class="dropzone-hint" id="hero-subtitle">{_esc(meta["hero_subtitle"])}</p>',
        html,
        flags=re.DOTALL,
    )

    # Dados estruturados específicos da página (substituem os da home).
    html = re.sub(
        r'<script type="application/ld\+json">.*?</script>',
        lambda _m: build_json_ld(slug),
        html,
        count=1,
        flags=re.DOTALL,
    )

    # Conteúdo único da página no lugar do FAQ genérico da home.
    html = re.sub(
        r'<section class="seo-faq-section" id="seo-faq-section".*?</section>',
        lambda _m: render_landing_section(slug),
        html,
        count=1,
        flags=re.DOTALL,
    )
    return html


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
