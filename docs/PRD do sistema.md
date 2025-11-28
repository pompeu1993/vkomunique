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
- **Processamento**: Script Python com Selenium (Headless).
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

## 4. Requisitos Não Funcionais
- **Escalabilidade**: Suportar múltiplas instâncias rodando em paralelo no AWS ECS.
- **Resiliência**: Retry em caso de falhas transientes (opcional, a definir).
- **Segurança**: Credenciais via variáveis de ambiente.

## 5. Entregáveis
- Código Fonte (Python/Selenium).
- Dockerfile otimizado.
- Documentação de Deploy (ECS).
- PRD e Fluxogramas (Este documento e anexos).

## 6. Estimativa e Contratação
- **Modelo**: Por hora (Estimativa 3-10h).
- **Manutenção**: Taxa mensal para ajustes e suporte.
