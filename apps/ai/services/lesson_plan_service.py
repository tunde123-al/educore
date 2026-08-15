"""
AI Lesson Plan Generation Service
"""

import logging
from typing import Dict, Any, Optional, List
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from io import BytesIO
from django.http import HttpResponse
from ai_services import LLMService, PromptManager

logger = logging.getLogger(__name__)
# ... rest of the file (no changes needed)

class LessonPlanService:
    """Service for generating AI-powered lesson plans"""
    
    def __init__(self):
        self.llm = LLMService()
        self.prompt_manager = PromptManager()
    
    def generate_lesson_plan(self, subject: str, topic: str, class_name: str, week: int, 
                            duration: int, academic_year: str, term: int,
                            learning_objectives: Optional[str] = None,
                            prior_knowledge: Optional[str] = None,
                            custom_instructions: Optional[str] = None) -> Dict[str, Any]:
        """Generate a comprehensive lesson plan"""
        try:
            lesson_data = {
                'subject': subject,
                'topic': topic,
                'class_name': class_name,
                'week': week,
                'duration': duration,
                'academic_year': academic_year,
                'term': term,
                'learning_objectives': learning_objectives or "To be determined",
                'prior_knowledge': prior_knowledge or "Basic understanding of the subject"
            }
            
            template = self.prompt_manager.get_template("lesson_plan")
            if not template:
                raise ValueError("Lesson plan template not found")
            
            prompt = template.render(**lesson_data)
            system_prompt = template.get_system()
            
            if custom_instructions:
                prompt += f"\n\nAdditional Instructions: {custom_instructions}"
            
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=2000
            )
            
            return {
                'lesson_plan': self._parse_lesson_plan(response.text),
                'raw_text': response.text,
                'tokens_used': response.tokens_used,
                'model': response.model,
                'provider': response.provider,
                'error': response.error
            }
            
        except Exception as e:
            logger.error(f"Error generating lesson plan: {str(e)}")
            return {'lesson_plan': None, 'error': str(e)}
    
    def _parse_lesson_plan(self, text: str) -> Dict[str, Any]:
        """Parse the lesson plan text into structured sections"""
        sections = {
            'objectives': [],
            'materials': [],
            'introduction': '',
            'main_activities': '',
            'practice': '',
            'conclusion': '',
            'teaching_methods': [],
            'assessment': '',
            'homework': '',
            'teacher_notes': ''
        }
        
        current_section = None
        for line in text.split('\n'):
            line = line.strip()
            if not line:
                continue
            
            lower_line = line.lower()
            if 'objective' in lower_line:
                current_section = 'objectives'
            elif 'materials' in lower_line or 'resources' in lower_line:
                current_section = 'materials'
            elif 'introduction' in lower_line or 'hook' in lower_line:
                current_section = 'introduction'
            elif 'main teaching' in lower_line or 'main activity' in lower_line:
                current_section = 'main_activities'
            elif 'practice' in lower_line or 'application' in lower_line:
                current_section = 'practice'
            elif 'conclusion' in lower_line or 'summary' in lower_line:
                current_section = 'conclusion'
            elif 'teaching method' in lower_line:
                current_section = 'teaching_methods'
            elif 'assessment' in lower_line:
                current_section = 'assessment'
            elif 'homework' in lower_line or 'extension' in lower_line:
                current_section = 'homework'
            elif 'teacher note' in lower_line or 'key point' in lower_line:
                current_section = 'teacher_notes'
            elif current_section and current_section in sections:
                if isinstance(sections[current_section], list):
                    if line.startswith('-') or line.startswith('•'):
                        sections[current_section].append(line)
                else:
                    if sections[current_section]:
                        sections[current_section] += '\n' + line
                    else:
                        sections[current_section] = line
        
        return sections
    
    def export_to_pdf(self, lesson_plan: Dict[str, Any]) -> HttpResponse:
        """Export lesson plan to PDF"""
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4
        
        y = height - 1 * inch
        
        p.setFont("Helvetica-Bold", 16)
        p.drawString(1 * inch, y, "LESSON PLAN")
        y -= 0.5 * inch
        
        p.setFont("Helvetica", 12)
        if 'metadata' in lesson_plan:
            meta = lesson_plan['metadata']
            p.drawString(1 * inch, y, f"Subject: {meta.get('subject', 'N/A')}")
            y -= 0.3 * inch
            p.drawString(1 * inch, y, f"Topic: {meta.get('topic', 'N/A')}")
            y -= 0.3 * inch
            p.drawString(1 * inch, y, f"Class: {meta.get('class_name', 'N/A')}")
            y -= 0.3 * inch
            p.drawString(1 * inch, y, f"Week: {meta.get('week', 'N/A')}")
            y -= 0.3 * inch
            p.drawString(1 * inch, y, f"Duration: {meta.get('duration', 'N/A')} minutes")
            y -= 0.5 * inch
        
        sections = lesson_plan.get('sections', {})
        for section_title, content in sections.items():
            if content:
                p.setFont("Helvetica-Bold", 12)
                p.drawString(1 * inch, y, section_title.upper())
                y -= 0.3 * inch
                
                p.setFont("Helvetica", 10)
                if isinstance(content, list):
                    for item in content[:10]:
                        p.drawString(1.2 * inch, y, f"• {item[:80]}")
                        y -= 0.2 * inch
                else:
                    p.drawString(1.2 * inch, y, content[:100])
                    y -= 0.3 * inch
                
                y -= 0.2 * inch
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="lesson_plan.pdf"'
        
        return response