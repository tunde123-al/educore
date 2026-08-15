from apps.configuration.services import ConfigurationService

class AIService:
    def __init__(self, school):
        self.config = ConfigurationService(school)

    def generate_report_comment(self, student, scores):
        prompt_template = self.config.get_ai_prompt('report_comment')
        # Fill the prompt with student data and scores
        # Use the LLM service to generate comment
        # Return comment