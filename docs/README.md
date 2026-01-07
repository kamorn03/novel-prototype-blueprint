# prompten-prototype-01

Prototype: สร้างนิยายเรื่องใหม่ด้วย “สไตล์” จาก corpus โฟลเดอร์ `novel-project/` (เลียนโทน/วิธีเล่า + รูปแบบหัวข้อแบบ `chapter1.md`) โดย **ห้ามคัดลอกประโยค/พล็อต**

## What this prototype does

- Index corpus จากโฟลเดอร์ `.md` (default exclude `sp*_nc.md`)
- สร้าง preset สำหรับเลือก subset ของ corpus
- สร้าง project ใหม่จาก corpus + user prompt
- Compose prompt (intent + style profile + style examples) เพื่อใช้เรียก LLM จริงในภายหลัง
- Anti-copy check แบบง่าย (SequenceMatcher) เพื่อบล็อก output ที่คล้าย corpus เกินไป

## What this prototype does NOT do

- ไม่เรียก Claude/Ollama จริง (คืนค่า `prompt` + `mock_draft` เพื่อให้เห็น flow)
- ไม่ใช้ DB จริง (เก็บ state แบบ in-memory)

## Run

จากโฟลเดอร์นี้:

```bash
pip install fastapi uvicorn
uvicorn main:app --reload
```

Open:
- http://127.0.0.1:8000/docs

## Quick start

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
    "project_prompt": "อยากได้แนวมอปลาย/ดราม่าเบาๆ ตัวเอกเป็นผู้หญิงพูดสุภาพ ผู้ชายพูดน้อย"
  }'
```

4) Generate chapter 1 prompt (and mock draft)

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

See also: `DESIGN.md`
