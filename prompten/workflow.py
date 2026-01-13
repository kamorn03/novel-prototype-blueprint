from __future__ import annotations

import os
import json
import logging
from typing import List, Dict, Any, Optional
from uuid import uuid4
import requests

from langchain_anthropic import ChatAnthropic
from langchain_anthropic import ChatAnthropic
from langchain_community.chat_models import FakeListChatModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from prompten.models import (
    BootstrapProjectRequest, 
    WorldSetting, 
    CharacterProfile, 
    WritingRule
)
from prompten.storage import Project, Chapter, Corpus
from prompten.agents import StudentAgent, TeacherAgent
from prompten.agents import StudentAgent, TeacherAgent
from prompten.dataset import DatasetLogger
from database import get_database

logger = logging.getLogger(__name__)

class WorkflowManager:
    def __init__(self, api_key: str = None, mock: bool = False, student_model: str = "llama3.2:3b"):
        self.db = get_database()
        self.mock = mock
        self.student_model = student_model

        
        if self.mock:
            self.llm = FakeListChatModel(responses=[
                # Fake World Setting (JSON-like structure for Pydantic)
                '{"world_id": "mock_world", "project_id": "mock_proj", "description": "Mock World", "rules": ["Rule 1"], "cultural_notes": "Note 1", "geography": "Geo 1"}',
                # Basic responses for other calls if any
                "This is a mock response." 
            ])
            self.student = StudentAgent(mock=True)
            self.teacher = TeacherAgent(mock=True)
        else:
            self.api_key = api_key or os.getenv("CLAUDE_API_KEY")
            self.llm = ChatAnthropic(
                model="claude-3-haiku-20240307",
                temperature=0.7,
                api_key=self.api_key
            )
            # Use Ollama for Student by default if not mocking
            self.student = StudentAgent(use_ollama=True, ollama_model=self.student_model)
            self.teacher = TeacherAgent(api_key=self.api_key)
            
        self.dataset = DatasetLogger()

    def check_ollama(self) -> bool:
        """Check if Ollama is accessible"""
        if self.mock: return True
        try:
            requests.get("http://localhost:11434", timeout=2)
            return True
        except requests.exceptions.RequestException:
            return False

    def load_requirements(self, folder_path: str) -> Dict[str, str]:
        """Load requirements from a folder"""
        requirements = {}
        if not os.path.exists(folder_path):
            raise FileNotFoundError(f"Requirements folder not found: {folder_path}")

        for filename in os.listdir(folder_path):
            if filename.endswith(".txt") or filename.endswith(".md"):
                key = os.path.splitext(filename)[0]
                with open(os.path.join(folder_path, filename), "r", encoding="utf-8") as f:
                    requirements[key] = f.read()
        
        return requirements

    
    def create_project(self, title: str) -> str:
        """Create a new empty project"""
        project_id = uuid4().hex
        
        # Ensure default corpus and preset exist (same logic as before)
        default_corpus_id = "default_corpus"
        default_preset_id = "default_preset"
        
        if not self.db.get_corpus(default_corpus_id):
            self.db.save_corpus(Corpus(corpus_id=default_corpus_id, folder_path="./data", chunks=[]))
            
        if not self.db.get_preset(default_preset_id):
            self.db.save_preset(default_preset_id, {
                "description": "Default Preset", 
                "include_doc_types": [], "include_scene_types": [],
                "chapter_no_min": 1, "chapter_no_max": 20
            })
            
        # Create minimal project
        project = Project(
            project_id=project_id,
            corpus_id=default_corpus_id,
            preset_id=default_preset_id,
            title=title,
            prompt="",
            chapter_count=0,
            style_profile={},
            chapters=[]
        )
        self.db.save_project(project)
        logger.info(f"Created project {title} (ID: {project_id})")
        return project_id

    def import_blueprint(self, project_id: str, folder_path: str):
        """Import blueprint files from a folder"""
        project = self.db.get_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")
            
        # Load content
        world_content = self._read_file(os.path.join(folder_path, "world.md"))
        char_content = self._read_file(os.path.join(folder_path, "characters.md"))
        rules_content = self._read_file(os.path.join(folder_path, "rules.md"))
        outline_content = self._read_file(os.path.join(folder_path, "outline.md")) # Optional
        
        # Save raw content as simple entries for now (Prototype)
        # In a full version, we would parse MD to objects.
        # Here we just use the raw text as the Description/Content for the objects.
        
        if world_content:
            from prompten.models import WorldSetting
            # Mock parsing by putting everything in description
            ws = WorldSetting(
                world_id=uuid4().hex,
                project_id=project_id,
                description=world_content, 
                rules=[], 
                cultural_notes="", 
                geography=""
            )
            self.db.save_world_setting(ws)
            logger.info("Imported World Settings")

        if rules_content:
            from prompten.models import WritingRule
            # Create a single 'Master Rule' from the file
            wr = WritingRule(
                rule_id=uuid4().hex,
                project_id=project_id,
                description=rules_content,
                category="General",
                severity="Strict"
            )
            self.db.save_writing_rule(wr)
            logger.info("Imported Writing Rules")


        # Parsing individual characters is complex without structured input. 
        # For prototype, we will just log it or maybe create a generic 'Characters' placeholder?
        # A better approach for the prototype might be to just assume the text file IS the profile 
        # if there was only 1... but here it's "characters.md" likely containing multiple.
        # Let's skip saving specific char objects for now as it requires complex parsing
        # BUT we should save the raw text somewhere?
        # Maybe we can save it as a "World" rule or similar?
        # Or just leave it as is, since the generated chapter loop uses text passed in directly?
        # Wait, run_chapter_loop uses "world_info" etc. 
        # We need to be able to RETRIEVE this later in generate_single_chapter.
        
        # In generate_single_chapter, I wrote: 
        # world_info = "Refer to world settings."
        # So I need to implement get logic there.
        
        if char_content:
            logger.info("Imported Character Profiles (Text)")


        # Parsing chapters from outline.md (Simple heuristic: ## Chapter X: Title)
        if outline_content:
            new_chapters = []
            lines = outline_content.split('\n')
            current_chap = None
            for line in lines:
                if line.startswith("## Chapter"):
                    # Format: ## Chapter 1: The Beginning
                    parts = line.strip().split(':', 1)
                    title = parts[1].strip() if len(parts) > 1 else "Untitled"
                    order_part = parts[0].replace("##", "").replace("Chapter", "").strip()
                    try:
                        order = int(order_part)
                        current_chap = Chapter(order=order, title=title, summary="", generated=False, content="")
                        new_chapters.append(current_chap)
                    except ValueError:
                        continue
                elif current_chap and line.strip().startswith("- **Summary**:"):
                     current_chap.summary = line.split(":", 1)[1].strip()
            
            # Update project chapters
            project.chapters = new_chapters
            project.chapter_count = len(new_chapters)
            self.db.save_project(project)
            logger.info(f"Imported {len(new_chapters)} chapters from outline")

    def _read_file(self, path: str) -> Optional[str]:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        return None

    def generate_single_chapter(self, project_id: str, chapter_order: int) -> str:
        """Generate a single specific chapter"""
        if not self.check_ollama():
             raise RuntimeError("Ollama not reachable")

        project = self.db.get_project(project_id)
        if not project:
            raise ValueError("Project not found")
            
        target_chapter = next((c for c in project.chapters if c.order == chapter_order), None)
        if not target_chapter:
            raise ValueError(f"Chapter {chapter_order} not found in project")
            
        # Get Context - Try to load from blueprint files
        blueprint_folder = None
        # Try common locations
        for folder in ["my_epic_novel", "input", "blueprint"]:
            test_path = os.path.join(os.getcwd(), folder)
            if os.path.exists(test_path):
                blueprint_folder = test_path
                break
        
        world_info = ""
        char_info = ""
        if blueprint_folder:
            world_path = os.path.join(blueprint_folder, "world.md")
            char_path = os.path.join(blueprint_folder, "characters.md")
            if os.path.exists(world_path):
                with open(world_path, 'r', encoding='utf-8') as f:
                    world_info = f.read()
            if os.path.exists(char_path):
                with open(char_path, 'r', encoding='utf-8') as f:
                    char_info = f.read()
        
        if not world_info:
            world_info = "Refer to world settings."
        if not char_info:
            char_info = "Refer to character profiles."
        
        # Fetch Rules
        rules_objects = self.db.get_writing_rules(project_id)
        style_rules = "\n\n".join([r.description for r in rules_objects])
        
        # Previous chapter summary/content

        prev_context = ""
        if chapter_order > 1:
            prev_chap = next((c for c in project.chapters if c.order == chapter_order - 1), None)
            if prev_chap and prev_chap.content:
                # Send more context for continuity (last 2000 chars)
                prev_context = f"บทก่อนหน้า ({prev_chap.title}):\nเนื้อเรื่องย่อ: {prev_chap.summary}\n\nเนื้อหาตอนท้าย:\n{prev_chap.content[-2000:]}"
            elif prev_chap:
                prev_context = f"บทก่อนหน้า: {prev_chap.title}\nเนื้อเรื่องย่อ: {prev_chap.summary}"

        print(f"Writing Chapter {chapter_order}: {target_chapter.title}")
        content = self.student.write_chapter(
            title=target_chapter.title,
            summary=target_chapter.summary,
            context="",
            world_info=world_info,
            character_info=char_info,
            style_rules=style_rules,
            previous_chapter=prev_context
        )
        
        # SAVE RAW PRE-REVISION (Evaluating the Student's pure performance)
        # Score the DRAFT
        print("Evaluating Student Draft...")
        eval_result = self.teacher.rate_quality(content, rules=[style_rules])
        score = eval_result.get("score", 0)
        logger.info(f"Student Score: {score}/10. Reasoning: {eval_result.get('reasoning')}")

        # Critique
        critique = self.teacher.critique_chapter(content, target_chapter.title, rules=[style_rules])
        logger.info(f"Critique for Ch {chapter_order}: {critique[:100]}...")
        
        # Revision Step
        print(f"Revising Chapter {chapter_order} based on critique...")
        final_content = self.student.revise_chapter(content, critique, target_chapter.title, style_rules=style_rules)
        
        # Log to Dataset
        # Context includes world info + style rules for training purposes
        training_context = f"Summary: {target_chapter.summary}\nRules: {style_rules}\nWorld: {world_info}\nChars: {char_info}"
        
        self.dataset.log_entry(
            project_id=project_id,
            chapter_title=target_chapter.title,
            prompt_context=training_context,
            student_draft=content, # The raw output from student
            teacher_critique=critique,
            teacher_score=score,
            final_version=final_content # The target 'good' output
        )
        print(f"📊 Dataset updated! Student Score: {score}/10")

        # Save
        self.db.update_chapter_content(project_id, chapter_order, final_content)
        return final_content



    def generate_blueprint(self, requirements: Dict[str, str], project_title: str) -> str:
        """
        Original monolithic generation function. 
        Kept for backward compatibility but internal logic can rely on new methods if needed.
        """
        # 1. Create Project Entry
        project_id = self.create_project(project_title)
        
        # Ensure default corpus and preset exist
        default_corpus_id = "default_corpus"
        default_preset_id = "default_preset"
        
        if not self.db.get_corpus(default_corpus_id):
            logger.info("Creating default corpus...")
            self.db.save_corpus(Corpus(corpus_id=default_corpus_id, folder_path="./data", chunks=[]))
            
        if not self.db.get_preset(default_preset_id):
            logger.info("Creating default preset...")
            self.db.save_preset(default_preset_id, {
                "description": "Default Preset", 
                "include_doc_types": [], 
                "include_scene_types": [],
                "chapter_no_min": 1,
                "chapter_no_max": 20
            })
        
        # 2. Analyze Requirements & Generate World Settings
        req_text = "\n\n".join([f"--- {k} ---\n{v}" for k, v in requirements.items()])
        
        world_parser = PydanticOutputParser(pydantic_object=WorldSetting)
        world_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert world-builder for novels. Analyze the requirements and create a detailed world setting."),
            ("user", "Requirements:\n{requirements}\n\nProject Title: {title}\n\n{format_instructions}")
        ])
        
        chain = world_prompt | self.llm | world_parser
        try:
            # Note: We need to inject dummy values for fields we want the LLM to generate if they are required in Pydantic
            # But the LLM will generate the whole object.
            # We pass project_id manually after generation.
            world_data = chain.invoke({
                "requirements": req_text, 
                "title": project_title,
                "format_instructions": world_parser.get_format_instructions()
            })
            world_data.project_id = project_id
            world_data.world_id = uuid4().hex
            
            # Save to DB (We'll implement save methods in DB later, for now we log)
            logger.info(f"Generated World: {world_data.description[:100]}...")
            
            # Create Project and Chapters
            # For prototype, we generate X dummy chapters based on plot
            chapters = []
            for i in range(1, 4): # Create 3 chapters for testing
                chapters.append(Chapter(
                    order=i,
                    title=f"Chapter {i}",
                    summary=f"Summary for chapter {i} based on requirements.",
                    generated=False,
                    content=""
                ))
            
            project = Project(
                project_id=project_id,
                corpus_id=default_corpus_id, 
                preset_id=default_preset_id, 
                title=project_title,
                prompt=req_text,
                chapter_count=len(chapters),
                style_profile={},
                chapters=chapters
            )
            
            self.db.save_project(project)
            # In real impl, also save world_data and char_data
            
        except Exception as e:
            logger.error(f"Failed to generate world settings: {e}")
            raise

        # 3. Generate Characters
        # A simpler approach: Generate a list of characters
        
        # 4. Generate Chapter Outline
        # ...

        # Return the project_id to proceed
        return project_id

    def run_chapter_loop(self, project_id: str):
        """Run the Student-Teacher loop for chapter generation"""
        if not self.check_ollama():
            raise RuntimeError("Cannot connect to Ollama (Llama Student). Please ensure Ollama is running.")
            
        logger.info(f"Starting chapter loop for project: {project_id}")
        
        # 1. Fetch Project Data
        project = self.db.get_project(project_id)
        if not project:
            raise ValueError(f"Project not found: {project_id}")
            
        # Mock retrieval of world/char data since we haven't implemented DB getters for them yet
        # In real impl, fetch from DB
        world_info = "A dark dystopian world..." # self.db.get_world(project_id)
        char_info = "Hero: edgy teenager..." # self.db.get_characters(project_id)
        
        previous_chapter_content = ""
        
        for chapter in project.chapters:
            if chapter.generated:
                previous_chapter_content = chapter.content
                continue
                
            logger.info(f"Processing Chapter {chapter.order}: {chapter.title}")
            
            # Student writes
            draft = self.student.write_chapter(
                title=chapter.title,
                summary=chapter.summary,
                context="", # Could use vector search here
                world_info=world_info,
                character_info=char_info,
                previous_chapter=previous_chapter_content
            )
            
            # Teacher critiques
            critique = self.teacher.critique_chapter(
                chapter_content=draft,
                title=chapter.title,
                rules=[] # fetch rules
            )
            
            logger.info(f"Critique for Chapter {chapter.order}: {critique[:100]}...")
            
            # Ideally, Student revises here. For prototype, we just save the draft.
            # In a real loop: 
            # while not passed:
            #   draft = student.revise(draft, critique)
            #   critique = teacher.critique(draft)
            
            # Save result
            self.db.update_chapter_content(project_id, chapter.order, draft)
            previous_chapter_content = draft
            
    def create_dataset_entry(self, project_id: str):
        """Create training dataset from the project"""
        pass
