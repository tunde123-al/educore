"""
Prompt Manager - Centralized prompt management with versioning and templates

Features:
- Template management
- Version control
- Context injection
- Prompt optimization
- History tracking
"""

import json
import hashlib
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
from django.core.cache import cache


@dataclass
class PromptTemplate:
    """Prompt template with metadata"""
    name: str
    template: str
    version: str = "1.0.0"
    description: str = ""
    variables: List[str] = field(default_factory=list)
    system_prompt: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def render(self, **kwargs) -> str:
        """
        Render the template with variables
        
        Args:
            **kwargs: Variables to inject
        
        Returns:
            Rendered prompt
        """
        try:
            return self.template.format(**kwargs)
        except KeyError as e:
            raise ValueError(f"Missing variable: {e}")
    
    def get_system(self, **kwargs) -> Optional[str]:
        """Render system prompt if exists"""
        if self.system_prompt:
            return self.system_prompt.format(**kwargs) if kwargs else self.system_prompt
        return None


class PromptManager:
    """
    Centralized prompt management
    
    Usage:
        manager = PromptManager()
        
        # Register a template
        manager.register_template(
            name="student_summary",
            template="Summarize the student named {name} in class {class}.",
            system_prompt="You are a teacher assistant..."
        )
        
        # Use template
        prompt = manager.render("student_summary", name="John", class="SS1")
        system = manager.get_system_prompt("student_summary")
    """
    
    def __init__(self, cache_timeout: int = 3600):
        self.cache_timeout = cache_timeout
        self.cache_key = "prompt_manager:templates"
        self._templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, PromptTemplate]:
        """Load templates from cache or initialize"""
        cached = cache.get(self.cache_key)
        if cached:
            return cached
        
        # Default templates
        templates = self._get_default_templates()
        cache.set(self.cache_key, templates, self.cache_timeout)
        return templates
    
    def _get_default_templates(self) -> Dict[str, PromptTemplate]:
        """Get default prompt templates"""
        return {
            "student_summary": PromptTemplate(
                name="student_summary",
                template="""
                Provide a comprehensive summary of the student {student_name}.
                
                Student Details:
                - Name: {student_name}
                - Class: {class}
                - Admission Number: {admission_number}
                - Gender: {gender}
                
                Academic Performance:
                {performance_data}
                
                Fee Status:
                {fee_status}
                
                Provide insights on:
                1. Academic strengths and weaknesses
                2. Recommendations for improvement
                3. Overall performance assessment
                """,
                description="Generate student performance summary",
                variables=["student_name", "class", "admission_number", "gender", "performance_data", "fee_status"],
                system_prompt="You are an experienced teacher analyzing student performance data."
            ),
            
            "class_performance_analysis": PromptTemplate(
                name="class_performance_analysis",
                template="""
                Analyze the class performance data for {class_name} ({term} {academic_year}).
                
                Class Size: {class_size}
                Subjects: {subjects}
                
                Performance Metrics:
                - Highest Scorers: {highest_scorers}
                - Lowest Scorers: {lowest_scorers}
                - Class Average: {class_average}
                - Pass Rate: {pass_rate}
                
                {additional_data}
                
                Provide analysis on:
                1. Overall class performance
                2. Subject-wise strengths and weaknesses
                3. Recommendations for improvement
                4. Students needing special attention
                """,
                description="Analyze class performance data",
                variables=["class_name", "term", "academic_year", "class_size", "subjects", 
                          "highest_scorers", "lowest_scorers", "class_average", 
                          "pass_rate", "additional_data"],
                system_prompt="You are an academic analyst specialized in educational data."
            ),
            
            "fee_analysis": PromptTemplate(
                name="fee_analysis",
                template="""
                Analyze the fee collection status for {school_name}.
                
                Total Students: {total_students}
                Total Fees Collected: {total_collected}
                Total Outstanding: {total_outstanding}
                Collection Rate: {collection_rate}%
                
                Debtor Analysis:
                {debtor_details}
                
                Provide analysis on:
                1. Fee collection trends
                2. Risk assessment
                3. Recommendations for improving collection
                4. Payment patterns
                """,
                description="Analyze fee collection status",
                variables=["school_name", "total_students", "total_collected", 
                          "total_outstanding", "collection_rate", "debtor_details"],
                system_prompt="You are a financial analyst for educational institutions."
            ),
            
            "attendance_insights": PromptTemplate(
                name="attendance_insights",
                template="""
                Analyze attendance data for {period} {academic_year}.
                
                Student: {student_name}
                Total Days: {total_days}
                Present: {present}
                Absent: {absent}
                Attendance Rate: {attendance_rate}%
                
                {additional_data}
                
                Provide insights on:
                1. Attendance patterns
                2. Trends and correlations
                3. Recommendations for improvement
                """,
                description="Analyze student attendance patterns",
                variables=["student_name", "period", "academic_year", "total_days", 
                          "present", "absent", "attendance_rate", "additional_data"],
                system_prompt="You are an education analyst specializing in student attendance."
            ),
            
            "report_comment": PromptTemplate(
                name="report_comment",
                template="""
                Generate a professional report card comment for a student.
                
                Student Information:
                - Name: {student_name}
                - Class: {class_name}
                - Academic Year: {academic_year}
                - Term: {term}
                
                Performance Summary:
                {performance_summary}
                
                Subject Scores:
                {subject_scores}
                
                Overall Performance:
                - Total Score: {total_score}/{total_possible}
                - Class Position: {position} out of {class_size}
                - Grade: {grade}
                
                Student Strengths:
                {strengths}
                
                Areas for Improvement:
                {weaknesses}
                
                Generate a professional, encouraging report comment that:
                1. Acknowledges the student's strengths
                2. Addresses areas for improvement constructively
                3. Provides specific, actionable recommendations
                4. Is encouraging and motivating
                5. Is appropriate for the student's age and grade level
                6. Maintains a professional teacher tone
                
                The comment should be 3-5 sentences long.
                """,
                description="Generate professional report card comments",
                variables=[
                    "student_name", "class_name", "academic_year", "term",
                    "performance_summary", "subject_scores", "total_score",
                    "total_possible", "position", "class_size", "grade",
                    "strengths", "weaknesses"
                ],
                system_prompt="You are an experienced teacher writing professional report card comments."
            ),
            
            "lesson_plan": PromptTemplate(
                name="lesson_plan",
                template="""
                Generate a detailed lesson plan for a classroom session.
                
                Lesson Details:
                - Subject: {subject}
                - Topic: {topic}
                - Class: {class_name}
                - Week: {week}
                - Duration: {duration} minutes
                - Academic Year: {academic_year}
                - Term: {term}
                
                Learning Objectives:
                {learning_objectives}
                
                Prior Knowledge Required:
                {prior_knowledge}
                
                Generate a comprehensive lesson plan including:
                
                1. LESSON OBJECTIVES (3-5 specific, measurable objectives)
                2. TEACHING MATERIALS AND RESOURCES
                3. LESSON STRUCTURE (Introduction, Main Activities, Practice, Conclusion)
                4. TEACHING METHODS
                5. ASSESSMENT
                6. HOMEWORK/EXTENSION ACTIVITIES
                7. TEACHER'S NOTES
                """,
                description="Generate detailed lesson plans",
                variables=[
                    "subject", "topic", "class_name", "week", "duration",
                    "academic_year", "term", "learning_objectives", "prior_knowledge"
                ],
                system_prompt="You are an experienced curriculum developer and teacher."
            ),
            
            "exam_generator": PromptTemplate(
                name="exam_generator",
                template="""
                Generate a comprehensive examination paper.
                
                Exam Details:
                - Subject: {subject}
                - Class: {class_name}
                - Term: {term}
                - Academic Year: {academic_year}
                - Duration: {duration} minutes
                - Total Marks: {total_marks}
                
                Topics Covered:
                {topics}
                
                Question Distribution:
                - MCQ Questions: {mcq_count}
                - Theory Questions: {theory_count}
                
                Generate a complete examination paper with:
                1. SECTION A: Multiple Choice Questions
                2. SECTION B: Theory Questions
                3. ANSWER KEY
                4. MARKING SCHEME
                """,
                description="Generate examination papers with answers",
                variables=[
                    "subject", "class_name", "term", "academic_year",
                    "duration", "total_marks", "topics", "mcq_count", "theory_count"
                ],
                system_prompt="You are an experienced examiner and curriculum specialist."
            ),
        }
    
    def register_template(self, template: PromptTemplate, overwrite: bool = False):
        """
        Register a new prompt template
        
        Args:
            template: PromptTemplate instance
            overwrite: Overwrite if template exists
        """
        if template.name in self._templates and not overwrite:
            raise ValueError(f"Template '{template.name}' already exists")
        
        self._templates[template.name] = template
        self._save_templates()
    
    def get_template(self, name: str) -> Optional[PromptTemplate]:
        """Get a template by name"""
        return self._templates.get(name)
    
    def render(self, name: str, **kwargs) -> str:
        """
        Render a template with variables
        
        Args:
            name: Template name
            **kwargs: Variables to inject
        
        Returns:
            Rendered prompt
        """
        template = self.get_template(name)
        if not template:
            raise ValueError(f"Template '{name}' not found")
        return template.render(**kwargs)
    
    def get_system_prompt(self, name: str, **kwargs) -> Optional[str]:
        """Get system prompt for a template"""
        template = self.get_template(name)
        if not template:
            raise ValueError(f"Template '{name}' not found")
        return template.get_system(**kwargs)
    
    def create_prompt(self, name: str, **kwargs) -> Dict[str, Any]:
        """
        Create a complete prompt with system instruction
        
        Returns:
            Dict with 'system' and 'user' keys
        """
        return {
            'system': self.get_system_prompt(name, **kwargs),
            'user': self.render(name, **kwargs)
        }
    
    def _save_templates(self):
        """Save templates to cache"""
        cache.set(self.cache_key, self._templates, self.cache_timeout)
    
    def list_templates(self) -> List[str]:
        """List all available template names"""
        return list(self._templates.keys())
    
    def get_template_info(self, name: str) -> Dict[str, Any]:
        """Get information about a template"""
        template = self.get_template(name)
        if not template:
            return None
        
        return {
            'name': template.name,
            'version': template.version,
            'description': template.description,
            'variables': template.variables,
            'created_at': template.created_at.isoformat(),
            'updated_at': template.updated_at.isoformat(),
            'has_system_prompt': bool(template.system_prompt),
        }