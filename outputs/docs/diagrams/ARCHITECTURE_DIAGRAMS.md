# CookTime AI — Architecture Diagrams

Kumpulan diagram arsitektur berdasarkan implementasi aktual **CookTime AI** (React + Vite + FastAPI + CPU Model Inference).

---

## 1. System Architecture

```mermaid
flowchart LR
    U["User Browser (127.0.0.1:5173)"] --> FE["React 19 + Vite + Sora + GSAP/Motion"]
    FE -->|"REST JSON /api/v1/*"| BE["FastAPI + Uvicorn (127.0.0.1:8000)"]
    BE --> REG["Model Registry (Lazy Load + Lock)"]
    BE --> RDS["Research Data Service (Allowlist + SHA-256)"]
    REG --> PREP["Preprocessing E3 (NFKC + Zero-Width Removal)"]
    PREP --> TFIDF["TF-IDF + LR (Joblib CPU)"]
    PREP --> BILSTM["BiLSTM E3 Seed 42 (PyTorch CPU, 351 tokens)"]
    PREP --> INDOBERT["IndoBERT E3 Seed 42 (Transformers Offline CPU, 384 tokens)"]
    RDS --> CSV["Verified Research CSV & JSON (artifacts/runtime/research)"]
    REG --> MOD["Verified Model Weights (artifacts/runtime/models)"]
```

---

## 2. Application Workflow

```mermaid
flowchart TD
    START["User Opens CookTime AI"] --> ROUTE{"Selected Route"}
    ROUTE -->|"/"| HOME["Landing Page: Blended Hero + Live Dataset Summary"]
    ROUTE -->|"/analyze"| ANALYZE["Recipe Analyzer Form"]
    ROUTE -->|"/research"| RES["Research Dashboard (Sections A-J + Charts + Tables)"]
    ROUTE -->|"/methodology"| METH["Methodology & Limitations (9 Sections)"]
    ANALYZE --> VAL{"Client Validation (Ingredients & Instructions)"}
    VAL -->|"Empty / Whitespace"| ERR["Show role=alert & Focus Field"]
    VAL -->|"Valid"| API["POST /api/v1/predict"]
    API --> RESCARD["Render Predictions, Probabilities, Latency & Warnings"]
```

---

## 3. Model Inference Pipeline

```mermaid
flowchart LR
    IN["Ingredients + Instructions (recipe_name excluded)"] --> CLEAN["NFKC + Strip U+200B..U+FEFF + Whitespace Collapse"]
    CLEAN --> E3["Format: Bahan: {ingredient} Instruksi: {instruction}"]
    E3 --> M1["TF-IDF + LR: Exported Scikit-Learn Pipeline"]
    E3 --> M2["BiLSTM: Regex + Casefold + Vocab + Max 351 Tokens"]
    E3 --> M3["IndoBERT: Local Tokenizer + Max 384 Tokens"]
    M1 --> OUT["Class ID (0=Fast, 1=Medium, 2=Slow) + Probabilities + CPU ms"]
    M2 --> OUT
    M3 --> OUT
```

---

## 4. Frontend-Backend Communication

```mermaid
sequenceDiagram
    participant B as Browser (React)
    participant V as Vite Proxy (/api)
    participant F as FastAPI (:8000)
    participant R as Model Registry (CPU)

    B->>V: GET /api/v1/models
    V->>F: Forward GET /api/v1/models
    F-->>B: 200 OK (tfidf_lr, bilstm, indobert status)
    B->>V: POST /api/v1/predict (ingredients, instructions, models)
    V->>F: Forward POST /api/v1/predict
    F->>R: Acquire model(s) (lazy init if not_loaded)
    R-->>F: Predictions + probabilities + truncation + timings
    F-->>B: 200 OK (status, warnings, results, processing_time_ms)
```

---

## 5. Research Data Integration

```mermaid
flowchart LR
    ZIP["Original Research Archives (5 Assets)"] --> PREP["scripts/prepare_assets.py (SHA-256 Verification)"]
    PREP --> ART["artifacts/runtime/ (dataset, models, research)"]
    ART --> CHK["integrity.py (Verify Manifest Checksums)"]
    CHK --> SVC["ResearchData Service (Snapshot Cache)"]
    SVC --> API["GET /api/v1/research/{overview,performance,...,methodology}"]
    API --> UI["Research Dashboard & Methodology Pages"]
```
