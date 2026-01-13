from typing import List, Dict
import os
from typing import List, Dict
import os
from langchain_anthropic import ChatAnthropic
from langchain_community.chat_models import FakeListChatModel
from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

class StudentAgent:
    def __init__(self, model_name="claude-3-haiku-20240307", temperature=0.7, api_key=None, mock=False, use_ollama=False, ollama_model="llama3.2:3b"):
        if mock:
            self.llm = FakeListChatModel(responses=[
                "This is a generated chapter content from Mock Student.",
                "This is the REVISED chapter content from Mock Student based on critique."
            ])
        elif use_ollama:
            self.llm = ChatOllama(
                model=ollama_model,
                temperature=temperature,
                base_url="http://localhost:11434"
            )
        else:
            self.llm = ChatAnthropic(
                model=model_name, 
                temperature=temperature,
                api_key=api_key or os.getenv("CLAUDE_API_KEY")
            )
    
    def write_chapter(self, title: str, summary: str, context: str, world_info: str, character_info: str, style_rules: str = "", previous_chapter: str = "") -> str:
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a creative Thai novel writer specializing in Chinese martial arts (กำลังภายใน/wuxia) novels with romantic and erotic elements. Your goal is to write engaging chapters based on the plot outline.

IMPORTANT RULES:
1. You MUST write the entire chapter in Thai language (ภาษาไทย) only.
2. The chapter must be at least 2000-3000 words long (approximately 4000-6000 Thai characters).
3. Use vivid descriptions, dialogue, and emotional depth.
4. Maintain consistency with character names and world settings.
5. Use classical/archaic Thai pronouns appropriate for Chinese martial arts novels:
   - Use "ข้า" (kha) for first person, NOT "ฉัน" or "ผม"
   - Use "เจ้า" (jao) for second person, NOT "เธอ" or "คุณ"
   - Use "นาง" (nang) for referring to women, "ท่าน" (than) for respected persons
   - Use formal/classical speech patterns throughout
6. For intimate/NC scenes:
   - Write explicit, sensual descriptions with emotional depth
   - Describe physical sensations, touches, kisses, and body movements in detail
   - Include dialogue expressing desire, pleasure, and emotional connection
   - Build tension gradually before climax
   - Use poetic but explicit language for body parts and actions
   - Connect the intimacy to the cultivation/magic system when appropriate
7. Ensure story continuity - follow directly from the previous chapter's events"""),
            ("user", """
เขียนบทที่ '{title}' เป็นภาษาไทย

เนื้อเรื่องย่อ:
{summary}

บริบทโลก:
{world_info}

ข้อมูลตัวละคร:
{character_info}

แนวทางการเขียน:
{style_rules}

บทก่อนหน้า:
{previous_chapter}

เขียนเนื้อหาบทนี้เป็นภาษาไทยทั้งหมด ความยาวอย่างน้อย 2000-3000 คำ

สำคัญ:
- เนื้อหาต้องต่อเนื่องจากบทก่อนหน้าโดยตรง
- ใช้ชื่อตัวละครตามที่กำหนด (หลี่อวิ๋น, ไป่หลิน)
- หากเป็นฉาก NC ให้บรรยายอย่างละเอียดและเร้าอารมณ์: การสัมผัส, จูบ, ลูบไล้, การสอดใส่, ความรู้สึกทางกาย, เสียงคราง, บทสนทนาแสดงความปรารถนา
- เชื่อมโยงการร่วมรักกับระบบพลังวัตร/การบำเพ็ญเพียรคู่ (Dual Cultivation)
""")
        ])
        chain = prompt | self.llm | StrOutputParser()
        return chain.invoke({
            "title": title,
            "summary": summary,
            "world_info": world_info,
            "character_info": character_info,
            "style_rules": style_rules,
            "previous_chapter": previous_chapter or "This is the start of the story."
        })

    def revise_chapter(self, original_content: str, critique: str, title: str, style_rules: str = "") -> str:
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a creative Thai novel writer specializing in Chinese martial arts (กำลังภายใน/wuxia) novels with romantic and erotic elements. You are refining your draft based on editorial feedback.

IMPORTANT RULES:
1. You MUST write the entire revised chapter in Thai language (ภาษาไทย) only.
2. The revised chapter must be at least 2000-3000 words long.
3. Maintain or improve the quality while addressing the critique.
4. Use classical/archaic Thai pronouns appropriate for Chinese martial arts novels:
   - Use "ข้า" (kha) for first person, NOT "ฉัน" or "ผม"
   - Use "เจ้า" (jao) for second person, NOT "เธอ" or "คุณ"
   - Use "นาง" (nang) for referring to women, "ท่าน" (than) for respected persons
   - Use formal/classical speech patterns throughout
5. For intimate/NC scenes: Write explicit, sensual descriptions with emotional depth and physical detail"""),
            ("user", """
นี่คือร่างเดิมของบท '{title}':
{original_content}

นี่คือคำวิจารณ์จากบรรณาธิการ:
{critique}

แนวทางการเขียน:
{style_rules}

กรุณาเขียนบทใหม่เป็นภาษาไทยทั้งหมด โดยแก้ไขตามคำวิจารณ์และปฏิบัติตามแนวทางการเขียน
ส่งออกเฉพาะเนื้อหาเรื่องที่แก้ไขแล้วเท่านั้น ความยาวอย่างน้อย 2000-3000 คำ
""")
        ])
        chain = prompt | self.llm | StrOutputParser()
        return chain.invoke({
            "title": title,
            "original_content": original_content,
            "critique": critique,
            "style_rules": style_rules
        })


class TeacherAgent:
    def __init__(self, model_name="claude-3-haiku-20240307", temperature=0.3, api_key=None, mock=False):
        if mock:
            self.llm = FakeListChatModel(responses=[
                '{"score": 7, "reasoning": "Mock evaluation score", "strengths": ["Plot"], "weaknesses": ["Pacing"]}',
                "This is a critique from Mock Teacher."
            ])
        else:
            self.llm = ChatAnthropic(
                model=model_name, 
                temperature=temperature,
                api_key=api_key or os.getenv("CLAUDE_API_KEY")
            )

    def critique_chapter(self, chapter_content: str, title: str, rules: List[str] = None) -> str:
        rules_text = "\n".join([f"- {r}" for r in rules]) if rules else "No specific constraints."
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a strict and experienced editor (Teacher). Your goal is to critique the student's work and provide actionable feedback for improvement."),
            ("user", """
Critique the following chapter: '{title}'

Content:
{chapter_content}

Adhere to these rules:
{rules}

Provide a structured critique focusing on:
1. Plot Consistency
2. Character Voice
3. Pacing
4. Adherence to Rules
""")
        ])
        chain = prompt | self.llm | StrOutputParser()
        return chain.invoke({
            "title": title,
            "chapter_content": chapter_content,
            "rules": rules_text
        })

    def rate_quality(self, content: str, rules: List[str] = None) -> Dict[str, Any]:
        """Rate the quality of the content on a scale of 0-10"""
        rules_text = "\n".join([f"- {r}" for r in rules]) if rules else "No specific constraints."
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a strict literary critic. Evaluate the following novel chapter based on the provided rules."),
            ("user", """
Content:
{content}

Rules:
{rules}

Provide a JSON output with the following fields:
- score (int): 0-10
- reasoning (str): Brief explanation
- strengths (list[str])
- weaknesses (list[str])

Only return valid JSON.
""")
        ])
        # Use simple str parser and json load for robustness if model is chatty, 
        # or use Pydantic parser if we want to be fancy. Let's use simplified JSON parsing.
        chain = prompt | self.llm | StrOutputParser()
        response = chain.invoke({
            "content": content,
            "rules": rules_text
        })
        
        # Simple cleanup to find JSON
        try:
            import json
            start = response.find('{')
            end = response.rfind('}') + 1
            if start != -1 and end != -1:
                return json.loads(response[start:end])
            return {"score": 0, "reasoning": "Failed to parse JSON", "raw": response}
        except Exception:
            return {"score": 0, "reasoning": "Failed to parse JSON", "raw": response}

