# DESIGN: Prompten (Prototype 01)

## Goal

ผู้ใช้ prompt ว่าอยากได้นิยายเรื่องใหม่ แต่ “เลียนสไตล์” จาก corpus ในโฟลเดอร์ `novel-project/` โดย:

- เลียน: โทน/คำ/สรรพนาม/จังหวะ/การสื่ออารมณ์/รูปแบบการเขียน
- แตกต่าง: world/lore/characters/chapters ใหม่
- **ห้ามคัดลอกประโยค/พล็อต**
- default exclude ไฟล์ `sp*_nc.md`
- output format ใช้ template แบบ `chapter1.md` (หัวข้อ/ส่วนประกอบ)

## High-level Architecture

### 1) Corpus Indexer

**Input:** folder path

**Process:**
- scan `.md`
- classify `doc_type` จาก path/ชื่อไฟล์:
  - `agent` (อยู่ใน `agents/`)
  - `outline` (ชื่อมี `outline`)
  - `chapter` (ชื่อ match `chapter\d+`)
  - `sp` (ชื่อ match `sp\d+`)
- default exclude `sp*_nc.md`
- chunking: split ด้วย blank lines เป็น paragraph-level chunks
- tag `scene_type`:
  - `dialogue` ถ้ามี `"` เยอะ
  - `narration` ถ้าแทบไม่มี
  - `mixed` ถ้าปนกัน

**Output:** corpus object (in-memory) + chunks[]

### 2) Presets

Preset คือ filter ที่เอาไปกรอง chunks เวลา retrieval

Prototype มี built-in:
- `all-folder`: include chapter+outline+agent, exclude nc
- `opening-arc`: chapter 1-5, exclude nc
- `dialogue-voice`: scene_type=dialogue, exclude nc

### 3) Style Profile

สร้าง “สรุปสไตล์” จาก corpus subset:
- สถิติคำลงท้าย/สรรพนามที่พบบ่อย (heuristic)
- signature notes แบบสั้นๆ

(ของจริงควรใช้ teacher model ช่วยสรุปเป็น JSON)

### 4) Prompt Composer

ประกอบ prompt 3 ชั้น:

1) **Intent**: user prompt + สรุป chapter requirement
2) **Style Profile**: rules ที่สรุปไว้
3) **Style Examples (RAG)**: ตัวอย่าง chunk 3-8 ชิ้นจาก corpus ตาม preset

แล้วบังคับ output format:

- `# Chapter {n}: {title}`
- `---`
- `## ตัวละครหลัก` (ตัวละครใหม่ของเรื่องนี้)
- `---`
- `## บทที่ {n}`

พร้อมข้อกำกับ:
- ห้ามคัดลอกประโยค/เหตุการณ์จากตัวอย่าง
- ห้ามใช้ชื่อ/สถานที่เดิมจาก corpus

### 5) Anti-copy Guardrail

หลังได้ draft:
- เปรียบเทียบกับ corpus chunks ด้วย similarity (prototype ใช้ `difflib.SequenceMatcher`)
- ถ้า similarity สูงกว่า threshold → ปฏิเสธและขอ rewrite

ของจริงแนะนำ:
- embedding similarity + n-gram overlap
- teacher review แบบ `style`/`consistency`

## Endpoints (Prototype)

- `POST /corpus/index`
- `GET /presets`
- `POST /presets/custom` (สร้าง preset ใหม่แบบง่าย)
- `POST /projects/bootstrap-from-corpus`
- `POST /agent/generate-chapter` (คืน prompt + mock draft + anti-copy check result)

## Production Roadmap (ต่อยอดจาก prototype)

1) แทน in-memory ด้วย DB tables (หรือ reuse `ClaudeOutput`)
2) แทน mock draft ด้วย `AIModelFactory` (student->evaluate->main rewrite)
3) เพิ่ม evaluation score log + routing policy
4) เพิ่ม MCP tools: `corpus.search`, `style.profile`, `prompt.compose`, `anti_copy.check`
