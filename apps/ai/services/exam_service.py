"""
AI Exam Generation Service
"""

import logging
import json
from typing import Dict, Any, Optional, List
from django.contrib.auth.models import User
from ai_services import LLMService, PromptManager
from apps.core.models import Subject

logger = logging.getLogger(__name__)
# ... rest of the file (no changes needed)

class ExamService:
    """Service for generating AI-powered examinations"""
    
    def __init__(self):
        self.llm = LLMService()
        self.prompt_manager = PromptManager()
    
    def generate_exam(self, subject: str, class_name: str, term: int, academic_year: str,
                     duration: int, total_marks: int, topics: List[str],
                     mcq_count: int = 20, theory_count: int = 5,
                     custom_instructions: Optional[str] = None) -> Dict[str, Any]:
        """Generate a complete examination paper"""
        try:
            exam_data = {
                'subject': subject,
                'class_name': class_name,
                'term': term,
                'academic_year': academic_year,
                'duration': duration,
                'total_marks': total_marks,
                'topics': ', '.join(topics),
                'mcq_count': mcq_count,
                'theory_count': theory_count
            }
            
            template = self.prompt_manager.get_template("exam_generator")
            if not template:
                raise ValueError("Exam generator template not found")
            
            prompt = template.render(**exam_data)
            system_prompt = template.get_system()
            
            if custom_instructions:
                prompt += f"\n\nAdditional Instructions: {custom_instructions}"
            
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=3000
            )
            
            return {
                'exam': self._parse_exam(response.text),
                'raw_text': response.text,
                'tokens_used': response.tokens_used,
                'model': response.model,
                'provider': response.provider,
                'error': response.error
            }
            
        except Exception as e:
            logger.error(f"Error generating exam: {str(e)}")
            return {'exam': None, 'error': str(e)}
    
    def _parse_exam(self, text: str) -> Dict[str, Any]:
        """Parse the exam text into structured format"""
        sections = {
            'section_a': [],
            'section_b': [],
            'answer_key': {},
            'marking_scheme': {}
        }
        
        current_section = None
        
        for line in text.split('\n'):
            line = line.strip()
            if not line:
                continue
            
            lower_line = line.lower()
            if 'section a' in lower_line or 'multiple choice' in lower_line:
                current_section = 'section_a'
            elif 'section b' in lower_line or 'theory' in lower_line:
                current_section = 'section_b'
            elif 'answer key' in lower_line:
                current_section = 'answer_key'
            elif 'marking scheme' in lower_line:
                current_section = 'marking_scheme'
            elif current_section:
                if current_section == 'section_a' and (line[0].isdigit() and '.' in line[:3]):
                    sections['section_a'].append(line)
                elif current_section == 'section_b' and (line[0].isdigit() and '.' in line[:3]):
                    sections['section_b'].append(line)
        
        return sections
    
    def generate_mcq_only(self, subject: str, class_name: str, count: int, 
                         topics: List[str]) -> Dict[str, Any]:
        """Generate only MCQ questions"""
        try:
            exam_data = {
                'subject': subject,
                'class_name': class_name,
                'count': count,
                'topics': ', '.join(topics)
            }
            
            template = self.prompt_manager.get_template("exam_mcq")
            if not template:
                raise ValueError("MCQ template not found")
            
            prompt = template.render(**exam_data)
            system_prompt = template.get_system()
            
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=2000
            )
            
            return {
                'questions': self._parse_mcq(response.text),
                'raw_text': response.text,
                'tokens_used': response.tokens_used,
                'model': response.model,
                'provider': response.provider,
                'error': response.error
            }
            
        except Exception as e:
            logger.error(f"Error generating MCQ: {str(e)}")
            return {'questions': None, 'error': str(e)}
    
    def _parse_mcq(self, text: str) -> List[Dict[str, Any]]:
        """Parse MCQ questions from text"""
        questions = []
        current_question = {}
        
        for line in text.split('\n'):
            line = line.strip()
            if not line:
                if current_question:
                    questions.append(current_question)
                    current_question = {}
                continue
            
            if line[0].isdigit() and '.' in line[:3]:
                if current_question:
                    questions.append(current_question)
                current_question = {'question': line, 'options': []}
            elif line.startswith('A.') or line.startswith('A)'):
                current_question['options'].append(line)
            elif line.startswith('B.') or line.startswith('B)'):
                current_question['options'].append(line)
            elif line.startswith('C.') or line.startswith('C)'):
                current_question['options'].append(line)
            elif line.startswith('D.') or line.startswith('D)'):
                current_question['options'].append(line)
            elif 'answer:' in line.lower():
                current_question['answer'] = line.split(':')[1].strip()
        
        if current_question:
            questions.append(current_question)
        
        return questions
    
    def generate_theory_only(self, subject: str, class_name: str, count: int,
                            topics: List[str], total_marks: int) -> Dict[str, Any]:
        """Generate only theory questions"""
        try:
            exam_data = {
                'subject': subject,
                'class_name': class_name,
                'count': count,
                'topics': ', '.join(topics),
                'total_marks': total_marks
            }
            
            template = self.prompt_manager.get_template("exam_theory")
            if not template:
                raise ValueError("Theory template not found")
            
            prompt = template.render(**exam_data)
            system_prompt = template.get_system()
            
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=2000
            )
            
            return {
                'questions': self._parse_theory(response.text),
                'raw_text': response.text,
                'tokens_used': response.tokens_used,
                'model': response.model,
                'provider': response.provider,
                'error': response.error
            }
            
        except Exception as e:
            logger.error(f"Error generating theory: {str(e)}")
            return {'questions': None, 'error': str(e)}
    
    def _parse_theory(self, text: str) -> List[Dict[str, Any]]:
        """Parse theory questions from text"""
        questions = []
        current_question = {}
        
        for line in text.split('\n'):
            line = line.strip()
            if not line:
                if current_question:
                    questions.append(current_question)
                    current_question = {}
                continue
            
            if line[0].isdigit() and '.' in line[:3]:
                if current_question:
                    questions.append(current_question)
                current_question = {'question': line, 'marks': None, 'sub_questions': []}
            elif 'marks' in line.lower():
                marks = ''.join(filter(str.isdigit, line))
                if marks:
                    current_question['marks'] = int(marks)
            elif 'a)' in line.lower() or 'a.' in line.lower():
                current_question['sub_questions'].append(line)
        
        if current_question:
            questions.append(current_question)
        
        return questions