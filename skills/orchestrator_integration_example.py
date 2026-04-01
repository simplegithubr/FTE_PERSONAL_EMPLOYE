"""
Example: Integrating Skills into GoldTierOrchestrator

This file shows how to modify your orchestrator_gold.py to use the new skill system.
Add these modifications to your existing orchestrator_gold.py file.
"""

# At the top of orchestrator_gold.py, add this import:
try:
    from skills.registry import SkillRegistry
except ModuleNotFoundError:
    from registry import SkillRegistry

class GoldTierOrchestrator:
    """
    Gold Tier Orchestrator with Skill System Integration
    """

    def __init__(self, vault_path: str):
        self.vault_path = vault_path
        # ... existing initialization code ...

        # Initialize Skill Registry
        self.skill_registry = SkillRegistry(
            vault_path=vault_path,
            orchestrator=self
        )

        # Auto-discover and register all skills
        self.skill_registry.auto_discover_skills()

        # Log registered skills
        skills = self.skill_registry.list_skills()
        self.logger.info(f'Registered {len(skills)} skills:')
        for skill in skills:
            self.logger.info(f'  - {skill["name"]} v{skill["version"]}: {skill["description"]}')

    def process_needs_action(self):
        """
        Process tasks in Needs_Action folder using skills
        """
        needs_action_dir = Path(self.vault_path) / 'Needs_Action'

        for task_file in needs_action_dir.glob('*.md'):
            try:
                # Read task file
                with open(task_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                # Parse frontmatter to get task type
                task_type = self._extract_task_type(content)

                # Get appropriate skill for task type
                skill = self.skill_registry.get_skill_by_task_type(task_type)

                if skill:
                    self.logger.info(f'Processing {task_file.name} with {skill.name} skill')

                    # Prepare task data
                    task_data = self._parse_task_file(task_file, content)

                    # Execute skill
                    result = skill.execute(task_data)

                    if result['success']:
                        self.logger.info(f'✓ Task processed: {result["message"]}')
                        # Move to Done folder
                        self._move_to_done(task_file)
                    else:
                        self.logger.error(f'✗ Task failed: {result.get("error")}')
                else:
                    self.logger.warning(f'No skill found for task type: {task_type}')

            except Exception as e:
                self.logger.error(f'Error processing {task_file.name}: {e}')

    def _execute_task(self, task_type: str, task_data: dict) -> dict:
        """
        Execute a task using the appropriate skill

        Args:
            task_type: Type of task (e.g., 'social_post', 'invoice', 'reply')
            task_data: Task parameters

        Returns:
            Execution result dictionary
        """
        # Use skill registry to execute task
        result = self.skill_registry.execute_skill(task_type, task_data)
        return result

    def create_social_post(self, platform: str, content: str, image_prompt: str = None):
        """
        Convenience method to create social media posts

        Args:
            platform: 'facebook', 'instagram', or 'both'
            content: Post content
            image_prompt: Optional AI image generation prompt
        """
        social_skill = self.skill_registry.get_skill('SocialPost')

        if not social_skill:
            self.logger.error('SocialPost skill not found')
            return {'success': False, 'error': 'Skill not found'}

        return social_skill.execute({
            'platform': platform,
            'content': content,
            'image_prompt': image_prompt,
            'require_approval': True
        })

    def generate_ceo_briefing(self, period: str = 'weekly'):
        """
        Generate CEO briefing

        Args:
            period: 'weekly' or 'monthly'
        """
        briefing_skill = self.skill_registry.get_skill('CEOBriefing')

        if not briefing_skill:
            self.logger.error('CEOBriefing skill not found')
            return {'success': False, 'error': 'Skill not found'}

        return briefing_skill.execute({'period': period})

    def classify_task(self, content: str, subject: str = '', sender: str = ''):
        """
        Classify a task using Classification skill

        Args:
            content: Task content
            subject: Subject line
            sender: Sender information

        Returns:
            Classification result
        """
        classification_skill = self.skill_registry.get_skill('Classification')

        if not classification_skill:
            return None

        result = classification_skill.execute({
            'content': content,
            'subject': subject,
            'sender': sender
        })

        return result.get('data') if result['success'] else None


# Example usage in your orchestrator's main loop:
def example_orchestrator_usage():
    """
    Example of how to use skills in your orchestrator
    """
    orchestrator = GoldTierOrchestrator(vault_path='E:/Personal AI Employee Hackathon 0/AI_Employee_Vault')

    # Example 1: Create a social media post with AI image
    result = orchestrator.create_social_post(
        platform='instagram',
        content='Check out our latest product launch! 🚀',
        image_prompt='Modern tech product on a sleek desk, professional photography, vibrant colors'
    )
    print(f"Social post result: {result['message']}")

    # Example 2: Generate CEO briefing
    result = orchestrator.generate_ceo_briefing(period='weekly')
    print(f"CEO briefing: {result['message']}")

    # Example 3: Classify incoming task
    classification = orchestrator.classify_task(
        content='Please send invoice for $500 for the consulting work',
        subject='Invoice Request',
        sender='client@example.com'
    )
    print(f"Task classified as: {classification['priority']} priority {classification['task_type']}")

    # Example 4: Process all tasks in Needs_Action
    orchestrator.process_needs_action()
