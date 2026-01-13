import os
import json
import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class DatasetLogger:
    def __init__(self, output_file: str = "fine_tuning_dataset.jsonl"):
        self.output_file = output_file
        
    def log_entry(self, 
                  project_id: str,
                  chapter_title: str,
                  prompt_context: str, 
                  student_draft: str, 
                  teacher_critique: str, 
                  teacher_score: int,
                  final_version: str):
        """
        Log a training example. 
        Format optimized for 'Instruction Tuning':
        - Instruction: Write chapter X...
        - Input: Context...
        - Output: Final Version (The Goal) 
        
        Also keeping draft/critique for 'RLHF' or critique-aware tuning.
        """
        
        entry = {
            "timestamp": datetime.now().isoformat(),
            "project_id": project_id,
            "chapter": chapter_title,
            "score": teacher_score,
            "data": {
                "instruction": f"Write the chapter '{chapter_title}'.",
                "input": prompt_context, # World info, rules, etc.
                "draft": student_draft,
                "critique": teacher_critique,
                "output": final_version # This is what we want the model to learn to produce directly!
            }
        }
        
        try:
            with open(self.output_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
            logger.info(f"Logged dataset entry for '{chapter_title}' (Score: {teacher_score})")
        except Exception as e:
            logger.error(f"Failed to log dataset entry: {e}")

    def get_stats(self):
        """Return basic stats about the dataset"""
        if not os.path.exists(self.output_file):
            return {"count": 0, "avg_score": 0}
            
        count = 0
        total_score = 0
        with open(self.output_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    count += 1
                    total_score += data.get("score", 0)
                except:
                    continue
        
        return {
            "count": count,
            "avg_score": total_score / count if count > 0 else 0
        }
