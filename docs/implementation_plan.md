# Novel Creation RAG Workflow Implementation Plan

## Goal Description
Implement a complete workflow for generating novels using an Agentic RAG approach. The system will read requirements from a local folder, use LangChain to generate a comprehensive project blueprint (World, Characters, Rules), and then execute a "Student-Teacher" generation loop where a Student AI writes chapters and a Teacher AI critiques and guides the process. Finally, the results will be formatted for fine-tuning.

## User Review Required
> [!IMPORTANT]
> This plan introduces new dependencies: `langchain` and `langchain-openai`. Ensure these are acceptable.
> The workflow assumes an OpenAI-compatible API key is available in `.env`.

## Proposed Changes

### Dependencies
#### [MODIFY] [pyproject.toml](file:///f:/LLM-novel/prompten-prototype-01/pyproject.toml)
- Add `langchain>=0.1.0`
- Add `langchain-openai>=0.0.5`

### Database Schema & Models
#### [MODIFY] [schema_postgres.sql](file:///f:/LLM-novel/prompten-prototype-01/schema_postgres.sql)
- Add tables: `world_settings`, `character_profiles`, `writing_rules`.
- Update `chapters` table to include `critique` and `revision_history`.

#### [MODIFY] [prompten/models.py](file:///f:/LLM-novel/prompten-prototype-01/prompten/models.py)
- Add Pydantic models for `WorldSetting`, `CharacterProfile`, `WritingRule`.

### Core Logic
#### [NEW] [prompten/workflow.py](file:///f:/LLM-novel/prompten-prototype-01/prompten/workflow.py)
- `WorkflowManager` class.
- `load_requirements_from_folder(path)`
- `generate_blueprint()`: Uses LangChain chains to create world/chars.
- `run_chapter_loop()`: Orchestrates the Student-Teacher interaction.

#### [NEW] [prompten/agents.py](file:///f:/LLM-novel/prompten-prototype-01/prompten/agents.py)
- `StudentAgent`: Generates story content.
- `TeacherAgent`: Critiques and provides feedback.

#### [NEW] [cli.py](file:///f:/LLM-novel/prompten-prototype-01/cli.py)
- Command-line interface to trigger the workflow.
- Usage: `python cli.py generate --input ./requirements --output ./novel`

### Integration
#### [MODIFY] [database.py](file:///f:/LLM-novel/prompten-prototype-01/database.py)
- Update `DatabaseStorage` and `InMemoryStorage` to handle new entities (World, Characters).

## Verification Plan

### Automated Tests
- Create `tests/test_workflow.py`.
- Mock OpenAI calls to test the logic flow of `WorkflowManager`.
- Test `InMemoryStorage` with new entities.
- Command: `pytest tests/test_workflow.py`

### Manual Verification
1.  Create a dummy requirements folder: `tests/data/dummy_reqs` containing `plot.txt`, `characters.txt`.
2.  Run the CLI: `python cli.py generate --input tests/data/dummy_reqs`.
3.  Check the output and verifying that `Blueprint`, `World`, and `Chapters` are created in the database (or printed to stdout if dry-run).
