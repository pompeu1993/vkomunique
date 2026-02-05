# Changelog

## [Unreleased]

## [0.1.1] - 2026-02-05

### Changed
- Atualizado o analisador de formulário para usar modelos Gemini Vision compatíveis (fallback para `gemini-pro-vision`).
- Refinado o prompt do Gemini para classificar estado da página: `registration_form`, `success`, `error`, `blocked`, `loading`.
- Implementado loop de interação contínua com visão (análise a cada carregamento) em `src/browser.py`.
- Ajustado `schema.prisma` para usar `provider = "prisma-client-py"` e permitir geração local.
- Atualizado `src/simulate_sqs.py` para usar `https://maxima.bet.br/` e gerar 5 números aleatórios.

### Added
- Logs explícitos confirmando envio de screenshot e modelo utilizado pela visão.
- Critérios de sucesso e erro retornados pelo analisador (detecção de conclusão e mensagens).

### Fixed
- Falha de geração do Prisma Client por caminho absoluto incorreto.
- Mensagens de erro mais informativas quando a análise de visão não retorna resultado.

### Added
- Configuração de `GEMINI_API_KEY` para habilitar Google Gemini Vision AI.
- Verificação para evitar reinicialização múltipla do thread de gravação.
- Logs detalhados em `src/main.py` para debugging.

- Logs detalhados em `src/main.py` para debugging.

### Changed
- Corrigido nome do modelo Gemini de `gemini-2.5-pro` para `gemini-1.5-pro`.
- Melhorado prompt do Gemini Vision para sites de apostas brasileiros (contexto em português).
- Adicionado tratamento de erro robusto para capturar exceções completas.

### Fixed
- Erro "threads can only be started once" ao executar automação.
- GIFs agora são salvos mesmo quando S3 não está configurado.

### Added
- Configuração de teste para `maxima.bet.br` com 5 números de telefone.

### Added
- Criação inicial da estrutura de documentação.
- `PRD do sistema.md`: Definição do escopo e requisitos.
- `Fluxo Mardmaid.md`: Fluxograma do processo de automação.
- `Esquema em Prisma.md`: Modelo de dados inicial para logs de execução.
- Infraestrutura Docker (`Dockerfile`, `docker-compose.yml`).
- Código fonte inicial (`src/main.py`, `src/browser.py`, `src/database.py`).
- Suporte a simulação local de AWS S3 (MinIO) e SQS (ElasticMQ).
- Integração com `undetected-chromedriver` para evasão de CAPTCHA e detecção de bots.
- Configurações avançadas de stealth: User-Agent customizado, override de `navigator.webdriver`, comandos CDP.
- Simulação de comportamento humano: delays aleatórios, digitação natural.
- Geração do Prisma Client Python.
- Script de teste de banco de dados (`src/test_database.py`).
- Lógica de cadastro genérica: detecção automática de campos (telefone, senha, termos) e botões de submit.
- Geração automática de senhas fortes.
- Script de teste para formulários genéricos (`src/test_generic_form.py` e `test_form.html`).
- Conversão do loop principal (`src/main.py`) para assíncrono.
- **Integração com Gemini Vision AI**: Análise inteligente de screenshots para detectar obstáculos (modais, CAPTCHAs, banners) e identificar seletores visualmente.
- Tratamento automático de obstáculos visuais (fechamento de modais, pop-ups).

### Changed
- Migração do banco de dados para SQLite em ambiente de desenvolvimento local (sem Docker).
- Conversão do módulo `src/database.py` para assíncrono (`async/await`).
- Atualização do schema Prisma: alteração de `Enum` para `String` (compatibilidade SQLite).
