# Fluxo de Automação - Bets

```mermaid
flowchart TD
    A[AWS SQS] -->|Mensagem: {phone, url}| B(Worker Service)
    B --> C{Iniciar Browser}
    C -->|Erro| D[Log Erro DB]
    C -->|Sucesso| E[Acessar URL]
    
    E --> F{Carregou?}
    F -->|Não| G[Captura Erro & GIF]
    F -->|Sim| H[Preencher Formulário]
    
    H --> I{Submissão OK?}
    I -->|Não| G
    I -->|Sim| J[Sucesso]
    
    G --> K[Upload GIF S3]
    J --> K
    
    K --> L[Salvar Registro no DB]
    L --> M[Fim]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bfb,stroke:#333,stroke-width:2px
```

## Sequência de Processamento

```mermaid
sequenceDiagram
    participant SQS as AWS SQS
    participant W as Worker (Python)
    participant BR as BrowserAutomation
    participant DB as Prisma DB
    participant S3 as S3/MinIO

    SQS->>W: Mensagem {phoneNumber, targetUrl}
    W->>DB: create_attempt(status=PENDING)
    W->>BR: start_session()
    BR->>BR: start_recording()
    W->>BR: perform_registration(targetUrl, phoneNumber)
    alt sucesso
        BR-->>W: true
        BR->>BR: capture_gif()
        BR->>S3: upload_file()
        S3-->>BR: URL evidência
        W->>DB: update_attempt(status=SUCCESS, gifUrl)
    else falha
        BR-->>W: false/exception
        BR->>BR: capture_gif()
        BR->>S3: upload_file() (fallback local)
        W->>DB: update_attempt(status=FAILURE, errorReason, gifUrl)
    end
    BR->>BR: stop_recording()
    BR->>BR: close()
```

Referências de código:
- Loop SQS: `src/main.py:100-146`
- Processamento: `src/main.py:27-99`
- Automação/Gravação/Evidência: `src/browser.py:58-89`, `src/browser.py:110-171`, `src/browser.py:292-345`
- Persistência: `src/database.py:10-43`
