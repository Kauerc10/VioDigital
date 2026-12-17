"""Conteúdo editorial das landing pages de SEO (dados puros, sem lógica de renderização).

Para adicionar um documento ao site, acrescente uma entrada em ``SEO_DOC_PAGES``:
``template_ids`` precisa existir em ``templates.json`` (há teste cobrindo isso).
"""
from __future__ import annotations

from typing import Any, Dict, Tuple

# Páginas de produto (além das landing pages) que entram no sitemap: (caminho, prioridade).
CORE_PAGES: Tuple[Tuple[str, str], ...] = (
    ("/", "1.0"),
    ("/documentos", "0.9"),
    ("/privacidade", "0.8"),
    ("/apoiar", "0.6"),
    ("/api-comercial", "0.6"),
)

PRIVACY_QA = (
    "O VioDigital envia o documento para algum servidor?",
    "Não. A leitura do QR Code e a verificação da assinatura digital acontecem no seu próprio navegador, "
    "via WebAssembly, sem upload de arquivos. Você pode conferir na aba Rede do navegador (F12) ou usar o "
    "site com a internet desligada depois do primeiro carregamento.",
)

OFFICIAL_QA = (
    "O VioDigital é um serviço oficial do governo?",
    "Não. É um projeto independente, gratuito e de código aberto (licença MIT), sem vínculo com o Serpro, "
    "a SENATRAN, os DETRANs ou qualquer órgão emissor. Ele apenas confere a assinatura digital do QR Code "
    "usando as chaves públicas oficiais.",
)

SITUACAO_VEICULO = (
    "A validação mostra restrições ou a situação atual do veículo?",
    "Não. A assinatura comprova que os dados contidos no QR Code foram emitidos pelo órgão oficial e não foram "
    "alterados desde a emissão. Ela não atesta o PDF ou o papel apresentado: compare os campos extraídos com os "
    "que aparecem no documento. Restrições posteriores (como bloqueio judicial, alienação ou comunicação de "
    "venda) exigem consulta às bases do DETRAN quando o ato exigir.",
)

SITUACAO_GENERICA = (
    "A validação mostra se o documento continua válido hoje?",
    "Ela comprova que os dados assinados no QR Code são autênticos e íntegros no momento da emissão, mas não "
    "o documento inteiro: compare os campos extraídos com os que aparecem no PDF ou no papel apresentado. "
    "Mudanças posteriores, como suspensão, baixa ou revogação, só constam no órgão emissor e precisam ser "
    "consultadas lá.",
)


def howto_qa(label: str) -> Tuple[str, str]:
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
            SITUACAO_VEICULO,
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
            SITUACAO_GENERICA,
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
            SITUACAO_VEICULO,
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
            SITUACAO_GENERICA,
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
                "O VioDigital confere a assinatura do QR Code do TIE e da CHA e organiza os dados para comparação com o documento. A decisão "
                "sobre o ato notarial continua sendo do cartório e pode exigir consulta à Capitania dos Portos.",
            ),
            SITUACAO_GENERICA,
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
            SITUACAO_GENERICA,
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
            SITUACAO_GENERICA,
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
            SITUACAO_GENERICA,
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
                "Não. Ele só comprova que os dados do QR Code foram emitidos pelo sistema oficial e não foram modificados. Dúvidas "
                "sobre o conteúdo ou sobre o profissional que emitiu devem ser tratadas com o emissor.",
            ),
            SITUACAO_GENERICA,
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
                "O VioDigital confere a assinatura do QR Code do documento estudantil digital. A regra de meia-entrada e a "
                "validade para cada estabelecimento seguem a política de quem concede o benefício.",
            ),
            SITUACAO_GENERICA,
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
            SITUACAO_GENERICA,
        ],
    },
}
