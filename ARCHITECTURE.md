# Architecture Diagram

## System Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        A[Text Input] --> E[Input Handler]
        B[Image Upload] --> C[OCR Handler]
        C --> E
        D[Audio Upload] --> F[ASR Handler]
        F --> E
    end
    
    subgraph "Multimodal Processing"
        E --> G[Extracted Text]
        G --> H{HITL Check}
        H -->|Low Confidence| I[User Edit]
        I --> G
        H -->|OK| J[Parser Agent]
    end
    
    subgraph "Agent Pipeline"
        J --> K[Intent Router Agent]
        K --> L[RAG Retrieval]
        L --> M[Solver Agent]
        M --> N[Verifier Agent]
        N --> O[Explainer Agent]
    end
    
    subgraph "Knowledge Layer"
        L --> P[FAISS/Chroma Index]
        P --> Q[Math Knowledge Base]
        Q --> L
    end
    
    subgraph "Memory Layer"
        J --> R[Memory Store]
        M --> R
        N --> R
        R --> S[SQLite DB]
        R --> T[Similar Problem Retrieval]
        T --> M
    end
    
    subgraph "Output Layer"
        O --> U[Solution Display]
        N --> V[Verification Display]
        O --> W[Explanation Display]
        R --> X[Feedback System]
    end
    
    subgraph "HITL Safeguards"
        H --> Y[Low OCR/ASR Confidence]
        J --> Z[Ambiguity Detection]
        N --> AA[Low Verification Confidence]
        Y --> I
        Z --> I
        AA --> I
    end
    
    style A fill:#e1f5ff
    style B fill:#e1f5ff
    style D fill:#e1f5ff
    style J fill:#fff4e1
    style K fill:#fff4e1
    style M fill:#fff4e1
    style N fill:#fff4e1
    style O fill:#fff4e1
    style P fill:#e8f5e9
    style R fill:#f3e5f5
    style U fill:#ffebee
```

## Agent Flow

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant OCR/ASR
    participant Parser
    participant Router
    participant RAG
    participant Solver
    participant Verifier
    participant Explainer
    participant Memory
    
    User->>UI: Upload/Enter Problem
    UI->>OCR/ASR: Extract Text
    OCR/ASR-->>UI: Text + Confidence
    
    alt Low Confidence
        UI->>User: Request Review
        User->>UI: Edit Text
    end
    
    UI->>Parser: Clean & Parse
    Parser-->>UI: Structured Problem
    
    UI->>Router: Classify Problem
    Router-->>UI: Problem Type + Strategy
    
    UI->>RAG: Retrieve Knowledge
    RAG-->>UI: Relevant Chunks
    
    UI->>Memory: Find Similar Problems
    Memory-->>UI: Similar Solutions
    
    UI->>Solver: Solve with Context
    Solver-->>UI: Solution + Steps
    
    UI->>Verifier: Verify Solution
    Verifier-->>UI: Verification Result
    
    alt Low Confidence
        UI->>User: Request Review
    end
    
    UI->>Explainer: Generate Explanation
    Explainer-->>UI: Step-by-Step Explanation
    
    UI->>Memory: Store Problem & Solution
    UI->>User: Display Results
    
    User->>UI: Provide Feedback
    UI->>Memory: Store Feedback
```

## Component Interaction

```mermaid
classDiagram
    class BaseAgent {
        +name: str
        +llm_model: str
        +process(input_data) AgentResult
    }
    
    class ParserAgent {
        +_clean_text(text) str
        +_structure_with_llm(text) dict
    }
    
    class IntentRouterAgent {
        +_classify_with_llm(problem) dict
    }
    
    class SolverAgent {
        +_solve_with_llm(problem, context) dict
        +_extract_numerical_answer(text) float
    }
    
    class VerifierAgent {
        +_verify_with_llm(problem, solution) dict
    }
    
    class ExplainerAgent {
        +_explain_with_llm(problem, steps) dict
    }
    
    class OCRHandler {
        +extract_text(image_path) tuple
        +extract_from_bytes(bytes) tuple
    }
    
    class ASRHandler {
        +extract_text(audio_path) tuple
        +extract_from_bytes(bytes) tuple
    }
    
    class RAGRetriever {
        +retrieve(query, top_k) list
        -_retrieve_faiss(query) list
        -_retrieve_chroma(query) list
    }
    
    class MemoryStore {
        +store_problem(...) int
        +store_solution(...) int
        +find_similar_problems(query) list
    }
    
    BaseAgent <|-- ParserAgent
    BaseAgent <|-- IntentRouterAgent
    BaseAgent <|-- SolverAgent
    BaseAgent <|-- VerifierAgent
    BaseAgent <|-- ExplainerAgent
    
    SolverAgent --> RAGRetriever : uses
    SolverAgent --> MemoryStore : uses
    MemoryStore --> RAGRetriever : uses
```

## Data Flow

```mermaid
flowchart LR
    A[Raw Input] --> B[Extracted Text]
    B --> C[Parsed Structure]
    C --> D[Problem Type]
    D --> E[Retrieved Knowledge]
    E --> F[Solution]
    F --> G[Verification]
    G --> H[Explanation]
    H --> I[User Feedback]
    I --> J[Memory Update]
    J --> K[Future Retrieval]
    K --> E
```

