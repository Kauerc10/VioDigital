# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Versionamento Semântico (SemVer)](https://semver.org/lang/pt-BR/).

## [Unreleased]

### Added
- **SEO por documento**: seis novas landing pages (`/validar-craf`, `/validar-conselhos`, `/validar-funcional`, `/validar-atestado`, `/validar-estudantil`, `/validar-estacionamento`), somando 11 páginas, cada uma com `<title>`, descrição, canonical, Open Graph, `<h1>` único, lista de modelos reconhecidos e FAQ próprios.
- Dados estruturados JSON-LD (`WebSite`, `WebApplication`, `BreadcrumbList`, `FAQPage`, `CollectionPage`, `ItemList`), com o FAQ idêntico ao texto visível.
- Módulo `viodigital.seo` como fonte única de SEO, compartilhado pelo build estático e pela API FastAPI (antes duplicado).
- Catálogo de `/documentos` renderizado em HTML estático no build (visível a crawlers sem JavaScript).
- Variável `VIODIGITAL_SITE_URL` para trocar o domínio canônico (canonical, sitemap, robots, Open Graph, `llms.txt`) sem editar código.
- Documento de teste sintético (`exemplo-crlv-teste.png`) em `/documentos`, gerado por `scripts/gerar_documento_teste.py`.
- Testes `tests/test_seo.py` e novos testes de prontidão de lançamento.

### Fixed
- FAQ das landing pages e JSON-LD deixam de afirmar que o documento inteiro é verificado: a assinatura cobre os dados do QR Code, e o usuário deve comparar os campos extraídos com o documento apresentado.
- `VIODIGITAL_SITE_URL` agora exige uma origem HTTP(S) válida (sem credenciais, caminho, query ou fragmento; barra final opcional) e a troca de domínio ocorre em uma única passada, sem duplicar subdomínios como `docs.vioweb.vercel.app`.
- Instrução do documento de teste usa o texto real do selo ("Assinatura Inválida / Não Autêntico").
- Textos sem promessa indevida: selo "LGPD & CNJ Compliant" virou "Código aberto · Sem upload"; "atendendo rigorosamente à LGPD" foi suavizado; a crítica não verificável a "ferramentas existentes" saiu de `/apoiar`; "oficial" deixou de qualificar o dicionário de templates; template 236 passou a ser descrito como CRA-PE (não MEC); a política de privacidade cita `viodigital.org`.
- Exemplo da API: instalação via repositório (`pip install ".[server,vision]"`) enquanto o PyPI não está publicado, Docker em segundo plano com checagem de `/api/health`, e `docker-compose.yml` com a porta presa a `127.0.0.1` (a API não tem autenticação).
- Contagem de templates exibida como "+160" (em vez de "161") nas páginas, READMEs, playbook e mensagens do worker, já que o catálogo embarcado tem mais entradas que o número antigo.
- README (PT/EN) em dia: domínio `viodigital.org`, selo de privacidade sem alegar conformidade, escopo correto da assinatura (dados do QR Code, não o PDF inteiro), template 236 como CRA-PE, crítica não verificável a concorrentes removida e seção do documento de teste.
- Página `/api-comercial` reposicionada como "Integração e API Self-Hosted" (Docker/pip); serviço gerenciado consta apenas como "sob consulta", sem promessa de nuvem, chave ou cobrança. A URL foi mantida para não quebrar links, sitemap e cache.
- Página `/api-comercial` deixa de prometer o que não existe: o exemplo `curl` aponta para a API local (Docker), o botão do Swagger (que dava 404 no site estático) virou link para o README, e a "API Cloud Gerenciada com chave e rate-limit" passou a constar como inexistente, com convite a abrir uma solicitação.
- Selo "SERPRO / SENATRAN" no cabeçalho, que sugeria vínculo oficial, trocado por "GRATUITO · MIT".

### Changed
- Site deixa de se apresentar como "Validador Oficial" e passa a "Validador Gratuito", coerente com o aviso de não afiliação.
- Metadados do pacote PyPI (`pyproject.toml`), `README` com imagens absolutas e smoke test do wheel antes da publicação.
- `sitemap.xml`, `llms.txt` e atalhos da home passam a listar todas as páginas de validação.

## [0.2.0] - 2026-11-18

### Added
- Execução criptográfica e óptica **100% no navegador via WebAssembly** (`Pyodide`, `ZXing-WASM`, `PDF.js` e decodificador `bpgdec8.js` para fotos biométricas BPG) isolada em Web Worker (`scanner.worker.js`), conforme [ADR 0003](docs/adr/0003-browser-wasm-pyodide-validation.md).
- Suporte a **PWA instalável e operação offline** via Service Worker híbrido (`sw.js`) com invalidação determinística de cache por hash de build (`/api/version` e `.wheel_hash`).
- Gerador de site estático (`src/viodigital/build_static.py`) com catálogo de **161 templates VIO** embutido, páginas dedicadas (`/documentos`, `/privacidade`, `/apoiar`, `/api-comercial`), rotas SEO (`/validar-crlv`, `/validar-cnh`, `/validar-atpv`, `/validar-cin`, `/validar-tie-marinha`), `robots.txt`, `sitemap.xml`, `llms.txt` e `404.html`.
- Controles avançados de câmera no leitor óptico via webcam: foco, zoom para foco fixo, rajada nítida e realce óptico (`camera-quality.js`).
- Suíte de testes E2E com Playwright validando tráfego externo zero e bloqueio ativo por CSP (`tests/test_e2e_privacy.py`), além de pipeline CI no GitHub Actions (`.github/workflows/ci.yml`).
- Arquivos de governança comunitária (`CODE_OF_CONDUCT.md`, `SECURITY.md`, templates de issue/PR com alertas LGPD) e empacotamento self-hosted em container (`Dockerfile` multi-stage não-root, `docker-compose.yml` e workflow de publicação no GHCR).

### Changed
- Rebranding completo do projeto de `VioWeb` para **VioDigital** com domínio canônico `https://vioweb.vercel.app` e shims mínimos de compatibilidade retroativa em `src/vioweb/`.
- Reorganização das dependências opcionais em `pyproject.toml` (`server`, `vision`, `dev`) com desacoplamento claro de `MissingDependencyError`.
- Camada unificada de apresentação de campos (`present()`) compartilhada entre CLI, API REST e WebAssembly.

### Fixed
- Correções na decodificação direta de fotografias BPG em canvas HTML5 e na recuperação de bytes binários do QR Code no worker WASM.
- Ajustes de ordenação de `Cache-Control` na Vercel (`vercel.json`), remoção de resíduos legados e alinhamento de rotas/CSP.

### Security
- Política estrita `Content-Security-Policy` (`default-src 'self'; connect-src 'self'`, `'wasm-unsafe-eval'`), removendo completamente `'unsafe-eval'` e fontes externas do Google Fonts.
- Endurecimento da API FastAPI: CORS sem credenciais, limite máximo de upload de 15 MB (`HTTP 413`), sanitização de respostas `500` e segregação de `Cache-Control`.

## 0.1.0 - 2026-11-10

### Added
- Núcleo criptográfico offline (`DigitalDocumentChecker`) para desempacotamento de envelopes binários VIO (versões 2, 4, 5 e 6 em 6-bit, 7-bit e BasE91) e tokens JWS `ES512` da CIN.
- Handlers dedicados para **CRLV-e** (Templates 10, 12, 62, 70), **CRV-e RENAVE** (Template 24), **CNH** (Templates 2, 4, 83), **ATPV-e** (Template 43) e `GenericHandler` sobre o catálogo oficial de 161 templates Serpro/VIO.
- Pipeline em memória de extração óptica de QR Code para PDFs (300 DPI) e imagens com priorização automática Multi-QR (ignorando selos de TJ e QR Codes PIX).
- Servidor local FastAPI e interface web notarial inicial com arraste de arquivos, colagem via `Ctrl+V` e botões de cópia rápida para sistemas de cartório.
- Documentação inicial de domínio e arquitetura (`CONTEXT.md`, `docs/adr/0001`, `docs/adr/0002`, `docs/vio-reverse-engineering.md`).

[Unreleased]: https://github.com/Kauerc10/VioDigital/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/Kauerc10/VioDigital/releases/tag/v0.2.0
