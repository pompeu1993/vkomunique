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
