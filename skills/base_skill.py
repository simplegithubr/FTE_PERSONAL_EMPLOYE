"""
Base Skill Class
All agent skills inherit from this abstract base class
"""
from abc import ABC, abstractmethod
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import logging
import json


class BaseSkill(ABC):
    """Abstract base class for all AI Employee skills"""

    def __init__(
        self,
        vault_path: str,
        orchestrator: Optional[Any] = None,
        name: str = "BaseSkill",
        description: str = "Base skill class",
        version: str = "1.0.0"
    ):
        """
        Initialize the skill

        Args:
            vault_path: Path to the Obsidian vault
            orchestrator: Reference to the orchestrator (optional)
            name: Skill name
            description: Skill description
            version: Skill version
        """
        self.name = name
        self.description = description
        self.version = version
        self.vault_path = Path(vault_path)
        self.orchestrator = orchestrator

        # Setup logging
        self.logger = logging.getLogger(f'Skill.{self.name}')
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

        # Common paths
        self.logs_dir = self.vault_path / 'Logs'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'

        # Ensure directories exist
        for directory in [self.logs_dir, self.needs_action, self.pending_approval,
                         self.approved, self.done]:
            directory.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the skill with given task data

        Args:
            task_data: Dictionary containing task parameters

        Returns:
            Dictionary with execution results:
            {
                'success': bool,
                'message': str,
                'data': Any (optional),
                'error': str (optional)
            }
        """
        pass

    def log_action(self, action: str, details: Dict[str, Any]) -> None:
        """
        Log an action to the audit trail

        Args:
            action: Action type/name
            details: Action details dictionary
        """
        try:
            log_file = self.logs_dir / f'{datetime.now().strftime("%Y-%m-%d")}.json'

            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'skill': self.name,
                'action': action,
                'details': details
            }

            # Read existing logs
            logs = []
            if log_file.exists():
                try:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                        if content:
                            logs = json.loads(content)
                            if not isinstance(logs, list):
                                logs = [logs]
                except json.JSONDecodeError:
                    self.logger.warning(f'Could not parse existing log file, creating new')
                    logs = []

            # Append new entry
            logs.append(log_entry)

            # Write back
            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(logs, f, indent=2, ensure_ascii=False)

            self.logger.info(f'Logged action: {action}')

        except Exception as e:
            self.logger.error(f'Failed to log action: {e}')

    def validate_task_data(self, task_data: Dict[str, Any], required_fields: list) -> tuple[bool, str]:
        """
        Validate that task_data contains required fields

        Args:
            task_data: Task data dictionary
            required_fields: List of required field names

        Returns:
            Tuple of (is_valid, error_message)
        """
        missing_fields = [field for field in required_fields if field not in task_data]

        if missing_fields:
            return False, f"Missing required fields: {', '.join(missing_fields)}"

        return True, ""

    def create_approval_request(
        self,
        action_type: str,
        content: str,
        priority: str = "high"
    ) -> Path:
        """
        Create an approval request file

        Args:
            action_type: Type of action requiring approval
            content: Markdown content for the approval request
            priority: Priority level (low/medium/high)

        Returns:
            Path to created approval file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f'{action_type}_{timestamp}.md'
        filepath = self.pending_approval / filename

        frontmatter = f"""---
type: {action_type}
created: {datetime.now().isoformat()}
status: pending_approval
priority: {priority}
skill: {self.name}
---

"""

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(frontmatter + content)

        self.logger.info(f'Created approval request: {filename}')
        return filepath

    def __str__(self) -> str:
        return f"{self.name} v{self.version}: {self.description}"

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name='{self.name}', version='{self.version}')>"
