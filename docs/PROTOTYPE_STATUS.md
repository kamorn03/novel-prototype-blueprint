# Prompten Prototype 01 — ทำอะไรไปแล้ว / วิธีใช้ / ทำต่ออะไร

ไฟล์นี้สรุปสถานะของ prototype ในโฟลเดอร์ `app/prompten-prototype-01` ว่าตอนนี้ทำอะไรได้แล้วบ้าง ทำไมถึงออกแบบแบบนี้ และถ้าจะทำให้ภาพสมบูรณ์ (production-ready) ต้องทำอะไรต่อเป็นลำดับ

---

## 1) ความเป็นมา (Why)

โปรเจกต์นี้ต้องการระบบที่:

- ผู้ใช้ prompt “อยากได้นิยายเรื่องใหม่”
- แต่ต้องเขียนให้มี **โทน/เสียงเล่าเรื่อง/คำ/สรรพนาม/การสื่ออารมณ์/รูปแบบ Markdown** เหมือน corpus ที่อยู่ในโฟลเดอร์ `f:/project-passive/novel-project/`
- เนื้อหาใหม่ต้อง **ไม่คัดลอกประโยคหรือพล็อต** จาก corpus
- default ต้อง **exclude** ไฟล์ `sp*_nc.md`
- output ควรยึดรูปแบบแบบ `chapter1.md` (เช่น `# Chapter ...`, `## ตัวละครหลัก`, `## บทที่ ...`)

ของจริงสามารถผูกกับระบบหลักใน `novel-writer-engine/app` (DB + AI models + review/training) ได้ แต่การ implement ทันทีจะใหญ่และยาก จึงทำเป็น prototype ที่ “รันได้” และ “เห็น flow ครบ” ก่อน

---

## 2) Prototype นี้ทำอะไรได้แล้ว (What’s done)

Prototype นี้เป็น FastAPI app ที่แสดง “แกน workflow” ของระบบ style-transfer โดยไม่พึ่ง DB/LLM จริง

### 2.1 Index corpus จากโฟลเดอร์
- อ่านไฟล์ `.md` ในโฟลเดอร์ที่ระบุ
- classify เอกสารเป็น `chapter | outline | agent | sp | unknown`
- default exclude `sp*_nc.md`
- chunk แบ่งเป็น paragraph-level (split ด้วยบรรทัดว่าง)
- tag `scene_type` แบบ heuristic:
  - `dialogue` ถ้ามี `"` เยอะ
  - `narration` ถ้าแทบไม่มี
  - `mixed` ถ้าปนกัน

**Endpoint**
- `POST /corpus/index`

### 2.2 Presets (เลือก subset ของ corpus เพื่อเลียนสไตล์)
มี preset built-in:
- `all-folder`: include chapter+outline+agent, exclude nc
- `opening-arc`: chapter 1-5, exclude nc
- `dialogue-voice`: scene_type=dialogue, exclude nc

และสร้าง preset ใหม่ได้

**Endpoints**
- `GET /presets`
- `POST /presets/custom`

### 2.3 สร้าง “project ใหม่” จาก corpus + preset
- เลือก corpus + preset
- สุ่มตัวอย่าง style examples (prototype: `k=30`) แล้วสรุปเป็น style profile แบบง่าย
- เก็บ project เป็น in-memory object

**Endpoint**
- `POST /projects/bootstrap-from-corpus`

### 2.4 Compose prompt สำหรับเขียนตอน (หัวใจของระบบ)
สร้าง prompt ที่ประกอบด้วย 3 ชั้น:

1) Intent: user prompt + requirement ของ chapter
2) Style profile: markers/voice hints + constraints
3) Style examples: ตัวอย่าง chunk ที่ดึงจาก corpus

พร้อมบังคับ output format ให้เหมือน `chapter1.md`

**Endpoint**
- `POST /agent/generate-chapter`

### 2.5 Anti-copy check (กัน output ที่คล้าย corpus เกินไป)
- prototype ใช้ `difflib.SequenceMatcher` เปรียบเทียบ draft กับ corpus chunks
- คืนผลว่า `passed` หรือ `rewrite` พร้อม top matches

> หมายเหตุ: ตอนนี้ใช้ mock draft (ไม่ได้เรียก LLM จริง) แต่โครง anti-copy และจุดที่ต้องเสียบ LLM ถูกวางไว้แล้ว

---

## 3) Prototype นี้ “ยังไม่ได้ทำ” (Scope ที่ตั้งใจตัดออก)

- ไม่เรียก Claude/Ollama จริง
- ไม่ทำ embeddings จริง / vector store จริง
- ไม่ใช้ DB จริง (in-memory เท่านั้น)
- ไม่ generate world/lore/characters/blueprint จริง
- ไม่มี agent loop เขียนครบทั้งเรื่อง (ยังแค่สร้าง prompt/ตัวอย่างตอน)

สิ่งที่ตัดออกพวกนี้คือส่วนที่ทำให้โปรดักชันซับซ้อน แต่ prototype ตั้งใจทำให้เห็นโครงและจุดต่อครบก่อน

---

## 4) วิธีใช้งาน (How to run + flow)

### 4.1 Run server

```bash
pip install fastapi uvicorn
uvicorn main:app --reload
```

เปิด docs:
- http://127.0.0.1:8000/docs

### 4.2 Flow ขั้นต่ำ

1) Index corpus

```bash
curl -X POST http://127.0.0.1:8000/corpus/index \
  -H "Content-Type: application/json" \
  -d '{
    "folder_path": "f:/project-passive/novel-project",
    "exclude_nc": true
  }'
```

2) List presets

```bash
curl http://127.0.0.1:8000/presets
```

3) Bootstrap project

```bash
curl -X POST http://127.0.0.1:8000/projects/bootstrap-from-corpus \
  -H "Content-Type: application/json" \
  -d '{
    "corpus_id": "<CORPUS_ID>",
    "preset_id": "all-folder",
    "project_title": "เรื่องใหม่",
    "project_prompt": "อยากได้แนวมอปลาย/ดราม่าเบาๆ ตัวเอกผู้หญิงพูดสุภาพ ผู้ชายพูดน้อย"
  }'
```

4) Generate prompt + mock draft สำหรับ chapter 1

```bash
curl -X POST http://127.0.0.1:8000/agent/generate-chapter \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "<PROJECT_ID>",
    "chapter_order": 1,
    "chapter_title": "วันแรกของเรื่องใหม่",
    "chapter_summary": "เปิดเรื่อง แนะนำตัวละครและปม",
    "target_words": 1500
  }'
```

ผลลัพธ์จะมี:
- `prompt`: prompt ที่ประกอบจาก corpus + preset + template
- `mock_draft`: draft จำลอง (แทน output ของ LLM)
- `anti_copy`: สรุปผลตรวจความคล้าย

---

## 5) ถ้าจะทำให้ “ภาพสมบูรณ์” ต้องทำอะไรต่อ (Roadmap แบบเป็นข้อ ๆ)

ด้านล่างคือ checklist ที่แนะนำเรียงตามความคุ้มค่า (ทำแล้วเห็นผลเร็ว → ทำแล้วเป็น production)

### Phase 1 — ทำให้เชื่อมกับระบบหลักได้ (จาก prototype → real)
- [ ] **แทน mock draft ด้วย LLM call จริง**
  - ใช้ `AIModelFactory` ของระบบหลัก (student/main)
  - ทำให้ endpoint คืน `draft` จริง
- [ ] **แทน anti-copy baseline เป็นของจริง**
  - อย่างน้อย: embedding similarity (ใช้ `services/embeddings.get_embedding`)
  - เพิ่ม n-gram overlap / near-duplicate detection
- [ ] **เพิ่ม logging/trace**
  - เก็บว่า retrieval หยิบไฟล์ไหนมา, similarity เท่าไหร่, ตัดสินใจ rewrite ไหม

### Phase 2 — ทำ RAG จริง + preset แบบจริงจัง
- [ ] **ทำ embeddings + vector store จริง**
  - เก็บ corpus chunks ลง DB (แนะนำ reuse `ClaudeOutput` ของระบบหลัก)
  - ทำ retriever ด้วย embeddings แทน random sampling
- [ ] **preset filtering แบบ metadata**
  - เก็บ metadata ชัดเจน: doc_type/scene_type/chapter_no/rating_hint/source_path
  - เพิ่ม preset แบบ “เลือกเฉพาะบางเรื่อง/บางตอน” ตามที่ต้องการ
- [ ] **style profile แบบ teacher summary**
  - ให้ main/teacher สรุปเป็น JSON: voice/dialogue/pacing/constraints/pronouns
  - เก็บไว้ใน `Novel.writing_style` หรือ `WritingPattern`

### Phase 3 — ทำ agent pipeline ให้สร้าง “ทั้งเรื่อง”
- [ ] **Bootstrap จริง**
  - สร้าง `Blueprint`, `World`, `Lore`, `Characters`, และ `Chapters(plan)` จาก prompt + style
- [ ] **Chapter loop**
  - student draft → evaluate → main rewrite (ถ้าจำเป็น) → save
  - มี budget/stop condition กันวนลูป
- [ ] **Evaluator**
  - heuristic style score (ถูก)
  - teacher review score (แพงแต่แม่น) ใช้เมื่อจำเป็น

### Phase 4 — ทำให้ maintainable + ปลอดภัย
- [ ] **Single source of truth สำหรับ chapter content**
  - ตกลงให้ชัดว่า content อยู่ไฟล์หรือ DB แล้วปรับ endpoints ให้สอดคล้อง
- [ ] **Auth / rate limit**
  - ป้องกันคนยิง generate/training แบบไม่ตั้งใจ
- [ ] **Testing**
  - unit tests: chunking/preset filtering/prompt composition/anti-copy
  - integration tests: end-to-end (mock LLM)

### Phase 5 — เสริมด้วย MCP (ถ้าจะทำ agent แบบ tool-using)
- [ ] ทำ MCP tools เช่น:
  - `corpus.search` (ค้นหา style examples)
  - `style.profile` (สร้าง/อ่าน style profile)
  - `prompt.compose` (ประกอบ prompt)
  - `anti_copy.check` (ตรวจใกล้เคียง)
  - `project.bootstrap` / `chapter.generate`

MCP จะช่วยให้ “agent layer” เรียกเครื่องมือแบบมี schema/permission/logging ชัดเจน และต่อยอดเป็น agent runtime ได้ง่าย

---

## 6) Mapping: ไฟล์หลักของ prototype อยู่ตรงไหน

- API entrypoint: `main.py`
- Indexer: `corpus_indexer.py`
- Presets: `presets.py`
- Retriever (sampling + filter): `retriever.py`
- Style profile (heuristic): `style_profile.py`
- Prompt composer: `prompt_composer.py`
- Anti-copy: `anti_copy.py`
- Mock LLM: `mock_model.py`

---

## 7) ข้อสังเกตสำคัญ (เพื่อกันความเข้าใจคลาดเคลื่อน)

- Prototype นี้ “ตั้งใจ” ให้ผลลัพธ์เป็น `prompt` เป็นหลัก เพราะของจริงคุณจะเสียบ LLM (Claude/Ollama) ทีหลัง
- การทำให้ "เลียนสไตล์" แบบแม่น ต้องมี 2 อย่างคู่กัน:
  - **Style Profile (กติกา)** เพื่อคุมสรรพนาม/โทน
  - **Retriever (ตัวอย่าง)** เพื่อให้เห็นภาษาจริง
- การกันลอก ต้องทำอย่างน้อย 2 ชั้น:
  - embedding similarity
  - rewrite policy ถ้าใกล้เคียง

---

**จบไฟล์**
