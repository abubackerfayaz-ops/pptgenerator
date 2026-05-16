# Architecture

## System Overview

```mermaid
flowchart TB
  subgraph frontend [React Frontend]
    UI[Dashboard and Workspace]
    Themes[Theme Engine]
    Charts[Chart Preview]
  end

  subgraph api [FastAPI Backend]
    Gateway[REST API Gateway]
    Orch[Agent Orchestrator]
    PPT[PPT Engine]
  end

  subgraph agents [Multi-Agent Layer]
    R[Research Agent]
    S[Summarizer Agent]
    P[Slide Planner Agent]
    V[Visual Agent]
    SP[Speaker Agent]
    RV[Reviewer Agent]
  end

  subgraph external [External Services]
    Gemini[Gemini API]
    Search[Tavily or SerpAPI]
    DB[(Supabase)]
  end

  UI --> Gateway
  Gateway --> Orch
  Orch --> R --> S --> P --> V --> SP --> RV
  R --> Search
  Orch --> Gemini
  Orch --> PPT
  PPT --> UI
  Gateway --> DB
```

## Deployment

```mermaid
flowchart LR
  User[User Browser] --> Vercel[Vercel Frontend]
  Vercel --> Render[Render FastAPI]
  Render --> Gemini[Gemini API]
  Render --> Tavily[Tavily API]
  Render --> Supabase[Supabase DB]
```

## Agent Pipeline

1. Research Agent — web search + key points
2. Summarizer Agent — narrative + sections
3. Slide Planner Agent — slide structure
4. Visual Agent — chart specifications
5. Speaker Agent — notes and timing
6. Reviewer Agent — quality and citations
7. PPT Engine — python-pptx export + PDF summary
