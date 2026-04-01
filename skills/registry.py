"""
Skill Registry
Dynamically loads and manages all available skills
"""
import importlib
import inspect
from pathlib import Path
from typing import Dict, List, Type, Optional
import logging
try:
    from skills.base_skill import BaseSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill


class SkillRegistry:
    """Registry for managing and accessing AI Employee skills"""

    def __init__(self, vault_path: str, orchestrator=None):
        """
        Initialize the skill registry

        Args:
            vault_path: Path to the Obsidian vault
            orchestrator: Reference to the orchestrator
        """
        self.vault_path = vault_path
        self.orchestrator = orchestrator
        self.skills: Dict[str, BaseSkill] = {}

        # Setup logging
        self.logger = logging.getLogger('SkillRegistry')
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def register_skill(self, skill_instance: BaseSkill) -> None:
        """
        Register a skill instance

        Args:
            skill_instance: Instance of a skill class
        """
        skill_name = skill_instance.name
        self.skills[skill_name] = skill_instance
        self.logger.info(f'Registered skill: {skill_name} v{skill_instance.version}')

    def get_skill(self, skill_name: str) -> Optional[BaseSkill]:
        """
        Get a skill by name

        Args:
            skill_name: Name of the skill

        Returns:
            Skill instance or None if not found
        """
        return self.skills.get(skill_name)

    def list_skills(self) -> List[Dict[str, str]]:
        """
        List all registered skills

        Returns:
            List of skill information dictionaries
        """
        return [
            {
                'name': skill.name,
                'description': skill.description,
                'version': skill.version
            }
            for skill in self.skills.values()
        ]

    def auto_discover_skills(self) -> None:
        """
        Automatically discover and register all skills in the skills/ directory
        """
        skills_dir = Path(__file__).parent

        # Find all Python files except __init__.py, base_skill.py, and registry.py
        skill_files = [
            f for f in skills_dir.glob('*_skill.py')
            if f.name not in ['base_skill.py', 'registry.py', '__init__.py']
        ]

        for skill_file in skill_files:
            try:
                # Import the module
                module_name = f'skills.{skill_file.stem}'
                module = importlib.import_module(module_name)

                # Find all classes that inherit from BaseSkill
                for name, obj in inspect.getmembers(module, inspect.isclass):
                    if (issubclass(obj, BaseSkill) and
                        obj is not BaseSkill and
                        obj.__module__ == module_name):

                        # Instantiate and register the skill
                        skill_instance = obj(
                            vault_path=self.vault_path,
                            orchestrator=self.orchestrator
                        )
                        self.register_skill(skill_instance)

            except Exception as e:
                self.logger.error(f'Failed to load skill from {skill_file.name}: {e}')

    def execute_skill(self, skill_name: str, task_data: dict) -> dict:
        """
        Execute a skill by name

        Args:
            skill_name: Name of the skill to execute
            task_data: Task data to pass to the skill

        Returns:
            Execution result dictionary
        """
        skill = self.get_skill(skill_name)

        if not skill:
            return {
                'success': False,
                'error': f'Skill not found: {skill_name}',
                'message': f'No skill registered with name "{skill_name}"'
            }

        try:
            self.logger.info(f'Executing skill: {skill_name}')
            result = skill.execute(task_data)
            return result

        except Exception as e:
            self.logger.error(f'Skill execution failed: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': f'Skill execution failed: {skill_name}'
            }

    def get_skill_by_task_type(self, task_type: str) -> Optional[BaseSkill]:
        """
        Get appropriate skill for a task type

        Args:
            task_type: Type of task (e.g., 'social_post', 'invoice', 'reply')

        Returns:
            Skill instance or None
        """
        # Map task types to skill names
        task_type_mapping = {
            'social_post': 'SocialPost',
            'facebook_post': 'SocialPost',
            'instagram_post': 'SocialPost',
            'invoice': 'Invoice',
            'reply': 'Reply',
            'email_reply': 'Reply',
            'summary': 'Summary',
            'audit': 'Audit',
            'ceo_briefing': 'CEOBriefing',
            'classification': 'Classification',
            'gmail_watch': 'GmailWatcher',
            'image_generation': 'ImageGeneration'
        }

        skill_name = task_type_mapping.get(task_type.lower())
        return self.get_skill(skill_name) if skill_name else None

    def __str__(self) -> str:
        return f"SkillRegistry with {len(self.skills)} registered skills"

    def __repr__(self) -> str:
        skill_names = ', '.join(self.skills.keys())
        return f"<SkillRegistry(skills=[{skill_names}])>"
