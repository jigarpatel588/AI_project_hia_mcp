             ┌──────────────────────┐
             │      User Login       │
             │ (auth_pages.py UI)    │
             └─────────┬────────────┘
                       │
                       ▼
             ┌──────────────────────┐
             │  Supabase Auth & DB   │
             │ (auth_service.py,     │
             │  session_manager.py)  │
             └─────────┬────────────┘
                       │
                       ▼
             ┌──────────────────────┐
             │  Upload Blood Report  │
             │ (analysis_form.py UI) │
             └─────────┬────────────┘
                       │
                       ▼
             ┌──────────────────────┐
             │   PDF Extractor       │
             │ (pdf_extractor.py)    │
             └─────────┬────────────┘
                       │
                       ▼
             ┌──────────────────────┐
             │ Build AI Prompt       │
             │ (prompts.py +         │
             │  agent_manager.py)    │
             └─────────┬────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │         Model Fallback Logic         │
        │ (model_fallback.py + ai_service.py)  │
        │--------------------------------------│
        │ Try Llama-4 Maverick → fallback →    │
        │ Llama-3.3 → Llama-3.1 → Llama-3-70B  │
        └─────────────────┬────────────────────┘
                          │
                          ▼
             ┌──────────────────────┐
             │  AI Response (Health  │
             │     Insights Text)    │
             └─────────┬────────────┘
                       │
                       ▼
             ┌──────────────────────┐
             │ Streamlit Frontend    │
             │ (main.py UI displays) │
             └─────────┬────────────┘
                       │
                       ▼
             ┌──────────────────────┐
             │ Save Session to DB    │
             │ (session_manager.py   │
             │  + script.sql schema) │
             └──────────────────────┘





    A[User Login<br/>(auth_pages.py UI)] --> B[Supabase Auth & DB<br/>(auth_service.py, session_manager.py)]
    B --> C[Upload Blood Report<br/>(analysis_form.py)]
    C --> D[PDF Extractor<br/>(pdf_extractor.py)]
    D --> E[Build AI Prompt<br/>(prompts.py + agent_manager.py)]
    E --> F[Model Fallback Logic<br/>(model_fallback.py + ai_service.py)]
    
    F -->|Primary| G1[Llama-4 Maverick]
    F -->|Fallback| G2[Llama-3.3]
    F -->|Fallback| G3[Llama-3.1]
    F -->|Fallback| G4[Llama-3-70B]

    G1 --> H[AI Response<br/>(Health Insights Text)]
    G2 --> H
    G3 --> H
    G4 --> H

    H --> I[Streamlit Frontend<br/>(main.py UI)]
    I --> J[Save Session to DB<br/>(session_manager.py + script.sql)]
