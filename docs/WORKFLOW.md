# Workflow — Prompten Prototype 01

ไฟล์นี้รวม workflow ของ `prompten-prototype-01` เป็น 2 มุมมอง:

1) **Flowchart (ภาพรวม)**
2) **Swimlane / Sequence (แยกบทบาทเป็นเลน)**

> หมายเหตุ: Mermaid จะแสดงผลใน Markdown viewer ที่รองรับ Mermaid (เช่น GitHub, VS Code extension, Obsidian ฯลฯ)

---

## 1) Flowchart (ภาพรวม)

```mermaid
flowchart TD
  A[User] -->|POST /corpus/index| B[Corpus Indexer]
  B --> C{exclude sp*_nc.md ?}
  C -->|yes| D[Skip NC files]
  C -->|no| E[Index all .md]
  D --> F[Scan .md + classify doc_type]
  E --> F
  F --> G[Chunk เป็น paragraphs + tag scene_type]
  G --> H[Store in-memory CORPORA[corpus_id]]
  H --> I[Return corpus_id]

  A -->|GET /presets| J[List presets]
  A -->|POST /presets/custom| K[Create custom preset]

  A -->|POST /projects/bootstrap-from-corpus| L[Bootstrap Project]
  L --> M[Load corpus_id + preset_id]
  M --> N[Retrieve sample chunks (prototype: random sample)]
  N --> O[Build style_profile (heuristic + template chapter1.md)]
  O --> P[Store in-memory PROJECTS[project_id]]
  P --> Q[Return project_id + style_profile]

  A -->|POST /agent/generate-chapter| R[Generate Chapter (Prototype)]
  R --> S[Retrieve style examples by preset (prefer dialogue)]
  S --> T[Compose prompt\n(intent + style_profile + examples + template)]
  T --> U[Mock model draft (placeholder)]
  U --> V[Anti-copy check (SequenceMatcher)]
  V --> W{passed?}
  W -->|yes| X[Return prompt + draft + anti_copy=accept]
  W -->|no| Y[Return prompt + draft + anti_copy=rewrite]
```

---

## 2) Swimlane / Sequence Diagram

### 2.1 Embedded Mermaid

```mermaid
sequenceDiagram
  autonumber
  participant U as User/Client
  participant API as FastAPI (prompten-prototype-01)
  participant IDX as CorpusIndexer
  participant RET as Retriever+Presets
  participant SP as StyleProfiler
  participant PC as PromptComposer
  participant AC as AntiCopyChecker
  participant LLM as LLM (Future: Student/Main)
  participant DB as DB/VectorStore (Future)

  %% Index Corpus
  U->>API: POST /corpus/index (folder_path, exclude_nc=true)
  API->>IDX: scan .md, classify doc_type
  IDX->>IDX: exclude sp*_nc.md (default)
  IDX->>IDX: chunk paragraphs + tag scene_type
  IDX-->>API: chunks + metadata
  API-->>U: corpus_id

  %% Presets
  U->>API: GET /presets
  API-->>U: built-in presets
  U->>API: POST /presets/custom (optional)
  API-->>U: preset_id created

  %% Bootstrap Project
  U->>API: POST /projects/bootstrap-from-corpus (corpus_id, preset_id, prompt)
  API->>RET: sample chunks by preset (prototype: random)
  RET-->>API: examples
  API->>SP: build style_profile (heuristic + template chapter1)
  SP-->>API: style_profile JSON
  API-->>U: project_id + style_profile

  %% Generate Chapter (Prototype)
  U->>API: POST /agent/generate-chapter (project_id, chapter info)
  API->>RET: retrieve examples (prefer dialogue)
  RET-->>API: examples
  API->>PC: compose prompt (intent + profile + examples + template)
  PC-->>API: composed_prompt

  Note over API,LLM: Future: replace mock draft with real LLM call
  API-->>U: composed_prompt + mock_draft (today)

  API->>AC: anti_copy_check(draft vs corpus chunks)
  AC-->>API: passed/rewrite + top_matches
  API-->>U: response {prompt, draft, anti_copy}

  %% Future extension (not in prototype)
  Note over API,DB: Future: persist corpus chunks + embeddings
  Note over API,LLM: Future: student draft -> evaluate -> main rewrite
```

### 2.2 Mermaid source file

ถ้าคุณอยากแปลงเป็นรูป (PNG/SVG) ให้ใช้ไฟล์นี้:

- `sequenceDiagram.mmd`
