# PRD - Microserviço de Automação de Cadastros (Bets)

## 1. Introdução
Este documento define o escopo técnico e funcional para o desenvolvimento de um microserviço de automação de cadastros em sites de apostas ("Bets"). O objetivo é simular usuários reais para gerar métricas de crescimento, contornando bloqueios de operadoras e Anatel no envio de SMS.

## 2. Problema de Negócio
- **Contexto**: Bloqueio de SMS de Bets por operadoras/Anatel.
- **Impacto**: Dificuldade em comprovar crescimento de base de usuários para investidores.
- **Solução**: Automatizar o cadastro simulando navegação real.

## 3. Escopo Técnico

### 3.1. Arquitetura Geral
- **Tipo**: Microserviço "Worker".
- **Input**: Fila AWS SQS (Mensagens contendo `telefone` e `url`).
- **Processamento**: Script Python com Selenium (Headless) e undetected-chromedriver.
- **Infraestrutura**: Docker (ECS), Escalável horizontalmente.
- **Rede**: Suporte a Proxy/VPN para rotação de IP.

### 3.2. Funcionalidades Principais
1.  **Consumo de Fila**: Ler mensagens do AWS SQS.
2.  **Navegação Automatizada**:
    - Abrir navegador (Chrome Headless).
    - Acessar URL alvo.
    - Localizar formulário de cadastro.
    - Preencher dados (Telefone da fila, Senha gerada aleatoriamente).
    - Submeter formulário.
3.  **Evidência Visual**:
    - Gravar GIF de toda a sessão de navegação.
    - Upload do GIF para AWS S3.
4.  **Persistência e Logs**:
    - Salvar resultado no Banco de Dados.
    - Campos: URL, Status (Sucesso/Erro), Motivo do Erro, Data/Hora, Link do GIF.
5.  **Tratamento de Erros**:
    - Identificar falhas (Elemento não encontrado, Timeout, Número já cadastrado).
    - Classificar erros.

### 3.3. Restrições e Assunções
- Uso de `undetected-chromedriver` para mitigar detecção de automação.
- Mensagens SQS seguem contrato: `{ "phoneNumber": string, "targetUrl": string }`.
- Evidências (GIF) são armazenadas em S3/MinIO; local em fallback.
- Variáveis sensíveis via `.env`, nunca commitadas.

## 4. Personas e Casos de Uso
- **Operador DevOps**: provisiona filas, buckets e tarefas ECS; monitora execução.
- **Analista de Growth**: consulta métricas de tentativas, sucesso e evidências.
- **Engenheiro de Software**: evolui lógica de automação e tratamento de obstáculos.

Casos:
- Disparo de cadastro em massa por fila SQS.
- Investigação de falhas com evidência visual e logs.

## 4. Requisitos Não Funcionais
- **Escalabilidade**: Suportar múltiplas instâncias rodando em paralelo no AWS ECS.
- **Resiliência**: Retry em caso de falhas transientes (opcional, a definir).
- **Segurança**: Credenciais via variáveis de ambiente.
- **Observabilidade**: Logs estruturados; sugestão de métricas (taxa de sucesso, tempo médio, erros por categoria).
- **Portabilidade**: Execução local com Docker Compose; produção em ECS.

## 5. Entregáveis
- Código Fonte (Python/Selenium).
- Dockerfile otimizado.
- Documentação de Deploy (ECS).
- PRD e Fluxogramas (Este documento e anexos).
- Documentos complementares: Arquitetura, Configuração, Setup, Operação, Segurança, Testes, API & Mensageria.

## 6. Estimativa e Contratação
- **Modelo**: Por hora (Estimativa 3-10h).
- **Manutenção**: Taxa mensal para ajustes e suporte.

## 7. Critérios de Aceite
- Consome mensagens SQS e processa cadastro com evidência.
- Persiste tentativas com status e motivo de erro.
- Suporta execução local (Docker Compose) e imagem pronta para ECS.
- Documentação completa em `docs/` com fluxos e configuração.

## 8. Riscos e Mitigações
- Detecção de bot/CAPTCHA: uso de UC + heurísticas; monitorar taxa de bloqueio.
- Mudança de layout do site: análise visual assistida por AI e seletores dinâmicos.
- Falhas de infraestrutura (S3/SQS): fallback local + retry controlado.

## 9. Referências de Código
- Loop SQS: `src/main.py:100-146`
- Processamento da mensagem: `src/main.py:27-99`
- Automação e evidência: `src/browser.py:110-171` e `src/browser.py:292-345`
- Persistência Prisma: `src/database.py:10-43`
 
## 10. Arquitetura Atual
- **Serviços (docker-compose.yml)**:
  - `worker`: build local, roda `python src/main.py`, depende de `db`, `komunique-minio`, `sqs-local-container`.
  - `db`: `postgres:15-alpine` expõe `5432` com volume `postgres_data`.
  - `komunique-minio`: MinIO (`9000` API / `9001` Console) com credenciais padrão de desenvolvimento.
  - `sqs-local-container`: ElasticMQ (`9324` API / `9325` UI) com configuração personalizada em `sqs/custom.conf`.
- **Banco de Dados**:
  - Desenvolvimento: `sqlite` (driver configurado em `schema.prisma:1-4`).
  - Produção sugerida: Postgres conforme `.env.example`.
- **Prisma Client Python**: gerado com interface `asyncio` (`schema.prisma:6-10`).
- **Rede**: `komunique-app-network` (bridge) compartilhada entre serviços.

## 11. Componentes do Sistema
- **Worker (Python)**:
  - Polling SQS e processamento por mensagem (`src/main.py:100-146`).
  - Cria tentativa `PENDING`, executa automação e atualiza status (`src/main.py:27-99`).
- **Automação (BrowserAutomation)**:
  - Sessão headless com anti-detecção; grava frames, interação humana simulada e submissão (`src/browser.py:17-57`, `src/browser.py:58-89`, `src/browser.py:110-171`).
  - Evidência: geração de GIF e upload para S3/MinIO com fallback local (`src/browser.py:292-345`).
- **Persistência (Database)**:
  - Prisma Client Python com métodos `create_attempt` e `update_attempt` (`src/database.py:10-43`).

## 12. Fluxos
- **Visão**: SQS → Worker → Browser → Evidência (S3/MinIO) → DB.
- **Diagramas**: ver `docs/Fluxo Mardmaid.md` (flowchart e sequência).
- **Estados**: `PENDING` → `SUCCESS` | `FAILURE` com `errorReason` opcional.

## 13. Modelo de Dados
- **Tabela**: `registration_attempts` (`schema.prisma:12-22`).
- **Campos**:
  - `id` (`uuid`), `phoneNumber` (string), `targetUrl` (string)
  - `status` (string: `PENDING` | `SUCCESS` | `FAILURE`)
  - `errorReason` (string opcional), `gifUrl` (string opcional)
  - `createdAt`, `updatedAt` (datas automáticas)

## 14. Configuração de Ambiente
- Arquivo `.env` (exemplo em `.env.example`):
  - `DATABASE_URL`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`
  - `SQS_QUEUE_URL`, `SQS_ENDPOINT_URL`, `S3_BUCKET_NAME`, `S3_ENDPOINT_URL`
  - `PROXY_URL` (opcional), `GEMINI_API_KEY` (opcional)
- Boas práticas:
  - Não versionar segredos; usar valores de exemplo/sanitizados.
  - Preferir gerenciadores de credenciais no ambiente.

## 15. Implantação e Execução
- **Local (Compose)**:
  - Preparar `.env` e subir: `docker-compose up -d`.
  - Prisma client é gerado no build (`Dockerfile:22-25`).
- **Produção (ECS sugerido)**:
  - Construir imagem via `Dockerfile`.
  - Configurar tarefa com permissões SQS/S3, variáveis e health checks.

## 16. Operação e Observabilidade
- **Logs**: `logging` estruturado (`src/main.py:18-21`), rastreio de erros e evidências.
- **Métricas sugeridas**: taxa de sucesso por domínio, tempo por tentativa, erros por categoria, throughput.
- **Evidências**: GIF por tentativa em S3/MinIO; fallback local (`evidence/`).

## 17. Segurança
- Segredos exclusivamente via ambiente; nunca em repositório.
- Políticas mínimas para acesso a filas e buckets.
- Considerações éticas/compliance sobre automação e anti-detecção.

## 18. Limitações Conhecidas
- Dependência de Chrome estável na imagem Docker.
- Recursos de análise visual (Gemini) são opcionais; sem chave, funções avançadas ficam inativas.
- Diretório `megateckagent/` é ignorado no VCS para evitar submódulo não configurado.

## 19. Entregáveis
- Código fonte, `Dockerfile`, `docker-compose.yml`.
- Documentos em `docs/`: PRD, Fluxos (Mermaid), Esquema Prisma, Changelog.
- Exemplos de `.env` e instruções de execução.
