"""
Summary Skill
Generates summaries of content, conversations, and documents
"""
from datetime import datetime
from typing import Dict, Any
try:
    from skills.base_skill import BaseSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill


class SummarySkill(BaseSkill):
    """Skill for generating content summaries"""

    def __init__(self, vault_path: str, orchestrator=None):
        super().__init__(
            vault_path=vault_path,
            orchestrator=orchestrator,
            name="Summary",
            description="Generate summaries of content and conversations",
            version="1.0.0"
        )

    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a summary

        Args:
            task_data: {
                'content': str,              # Content to summarize
                'summary_type': str,         # 'brief', 'detailed', 'bullet_points'
                'max_length': int (optional) # Maximum summary length
            }

        Returns:
            Result dictionary with summary
        """
        # Validate required fields
        is_valid, error_msg = self.validate_task_data(task_data, ['content'])
        if not is_valid:
            return {
                'success': False,
                'error': error_msg,
                'message': 'Missing required field: content'
            }

        content = task_data['content']
        summary_type = task_data.get('summary_type', 'brief')
        max_length = task_data.get('max_length', 500)

        try:
            self.logger.info(f'Generating {summary_type} summary')

            # Generate summary based on type
            if summary_type == 'brief':
                summary = self._generate_brief_summary(content, max_length)
            elif summary_type == 'detailed':
                summary = self._generate_detailed_summary(content, max_length)
            elif summary_type == 'bullet_points':
                summary = self._generate_bullet_summary(content)
            else:
                summary = self._generate_brief_summary(content, max_length)

            # Log the action
            self.log_action('summary_generated', {
                'summary_type': summary_type,
                'content_length': len(content),
                'summary_length': len(summary)
            })

            return {
                'success': True,
                'message': 'Summary generated successfully',
                'data': {
                    'summary': summary,
                    'summary_type': summary_type,
                    'original_length': len(content),
                    'summary_length': len(summary)
                }
            }

        except Exception as e:
            self.logger.error(f'Summary generation error: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': f'Failed to generate summary: {str(e)}'
            }

    def _generate_brief_summary(self, content: str, max_length: int) -> str:
        """Generate a brief summary"""
        # Simple extraction of first sentences
        sentences = content.split('.')
        summary = []
        current_length = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            if current_length + len(sentence) > max_length:
                break
            summary.append(sentence)
            current_length += len(sentence)

        return '. '.join(summary) + '.'

    def _generate_detailed_summary(self, content: str, max_length: int) -> str:
        """Generate a detailed summary"""
        # For now, return first portion of content
        # In production, use AI summarization API
        if len(content) <= max_length:
            return content
        return content[:max_length] + '...'

    def _generate_bullet_summary(self, content: str) -> str:
        """Generate bullet point summary"""
        # Extract key sentences as bullet points
        sentences = [s.strip() for s in content.split('.') if s.strip()]
        bullets = []

        for i, sentence in enumerate(sentences[:5]):  # Max 5 bullets
            bullets.append(f"- {sentence}")

        return '\n'.join(bullets)


if __name__ == "__main__":
    # Test the summary skill
    import os

    # Use actual vault path instead of temporary directory
    vault_path = r"E:\Personal AI Employee Hackathon 0\AI_Employee_Vault"

    print("Testing Summary Skill...")
    print("-" * 50)
    print(f"Using vault path: {vault_path}")

    # Create required directories if they don't exist
    os.makedirs(os.path.join(vault_path, "Logs"), exist_ok=True)

    skill = SummarySkill(vault_path=vault_path)

    # Sample content
    sample_content = """
        Artificial Intelligence is transforming the way businesses operate.
        Companies are using AI to automate repetitive tasks and improve decision-making.
        Machine learning algorithms can analyze vast amounts of data quickly.
        Natural language processing enables computers to understand human language.
        Computer vision allows machines to interpret visual information.
        AI is being applied in healthcare, finance, manufacturing, and many other industries.
        The technology continues to evolve rapidly with new breakthroughs every year.
        """

    # Test cases
    test_cases = [
        {
            'content': sample_content,
            'summary_type': 'brief',
            'max_length': 200
        },
        {
            'content': sample_content,
            'summary_type': 'detailed',
            'max_length': 300
        },
        {
            'content': sample_content,
            'summary_type': 'bullet_points'
        }
    ]

    for i, task_data in enumerate(test_cases, 1):
        print(f"\nTest {i}:")
        print(f"Summary Type: {task_data['summary_type']}")
        if 'max_length' in task_data:
            print(f"Max Length: {task_data['max_length']}")

        result = skill.execute(task_data)

        if result['success']:
            data = result['data']
            print(f"Status: SUCCESS")
            print(f"Original Length: {data['original_length']} chars")
            print(f"Summary Length: {data['summary_length']} chars")
            print(f"\nSummary:\n{data['summary']}")
        else:
            print(f"Status: FAILED")
            print(f"Error: {result['error']}")

    print("\n" + "-" * 50)
    print("All tests completed!")
