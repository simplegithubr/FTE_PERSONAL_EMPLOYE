# AI Employee Skills System - Documentation

## Overview

The Skills System is a modular, extensible architecture for the Personal AI Employee project. All AI functionality is implemented as discrete, reusable skills that can be composed and orchestrated to handle complex business tasks.

## Architecture

```
skills/
├── base_skill.py              # Abstract base class for all skills
├── registry.py                # Skill discovery and management
├── image_generation_skill.py  # AI image generation
├── social_post_skill.py       # Social media posting
├── invoice_skill.py           # Invoice creation
├── reply_skill.py             # Message replies
├── summary_skill.py           # Content summarization
├── audit_skill.py             # Audit logging
├── ceo_briefing_skill.py      # Business briefings
├── classification_skill.py    # Task classification
└── gmail_watcher_skill.py     # Gmail monitoring
```

## Core Concepts

### BaseSkill

All skills inherit from `BaseSkill` which provides:
- Logging infrastructure
- Audit trail logging via `log_action()`
- Approval request creation via `create_approval_request()`
- Task data validation via `validate_task_data()`
- Common vault paths (needs_action, pending_approval, etc.)

### SkillRegistry

The registry manages all skills:
- **Auto-discovery**: Automatically finds and loads all `*_skill.py` files
- **Skill lookup**: Get skills by name or task type
- **Execution**: Execute skills with error handling

### Skill Execution Pattern

```python
result = skill.execute(task_data)

# Result format:
{
    'success': bool,
    'message': str,
    'data': dict (optional),
    'error': str (optional)
}
```

## Quick Start

### 1. Run the Demo

```bash
cd "E:\Personal AI Employee Hackathon 0"
python demo_skills.py
```

This will demonstrate all skills and create sample outputs.

### 2. Integrate with Orchestrator

```python
from skills.registry import SkillRegistry

class YourOrchestrator:
    def __init__(self, vault_path):
        self.vault_path = vault_path

        # Initialize skill registry
        self.skill_registry = SkillRegistry(
            vault_path=vault_path,
            orchestrator=self
        )

        # Auto-discover all skills
        self.skill_registry.auto_discover_skills()

    def process_task(self, task_type, task_data):
        # Execute skill by name
        return self.skill_registry.execute_skill(task_type, task_data)
```

### 3. Use Individual Skills

```python
from skills.registry import SkillRegistry

vault_path = 'E:/Personal AI Employee Hackathon 0/AI_Employee_Vault'
registry = SkillRegistry(vault_path=vault_path)
registry.auto_discover_skills()

# Create social media post with AI image
social_skill = registry.get_skill('SocialPost')
result = social_skill.execute({
    'platform': 'instagram',
    'content': 'Check out our new product! 🚀',
    'image_prompt': 'Modern tech product, professional photography',
    'require_approval': True
})

print(result['message'])
```

## Skill Reference

### ImageGenerationSkill

**Purpose**: Generate AI images from text prompts

**Task Data**:
```python
{
    'prompt': str,              # Required: Image generation prompt
    'style': str,               # Optional: 'realistic', 'artistic', 'cartoon'
    'size': str,                # Optional: '1024x1024', '512x512'
    'filename': str             # Optional: Custom filename
}
```

**Returns**: Image path in `Generated_Images/` folder

**Example**:
```python
image_skill.execute({
    'prompt': 'Futuristic AI assistant, digital art',
    'style': 'realistic',
    'size': '1024x1024'
})
```

### SocialPostSkill

**Purpose**: Post to Facebook/Instagram with optional AI images

**Task Data**:
```python
{
    'platform': str,            # Required: 'facebook', 'instagram', 'both'
    'content': str,             # Required: Post text
    'image_prompt': str,        # Optional: AI image prompt
    'image_path': str,          # Optional: Existing image path
    'require_approval': bool    # Optional: Default True
}
```

**Returns**: Approval file path or post result

**Example**:
```python
social_skill.execute({
    'platform': 'instagram',
    'content': 'New product launch! 🎉',
    'image_prompt': 'Product on desk, professional photo',
    'require_approval': True
})
```

### InvoiceSkill

**Purpose**: Create invoices with approval workflow

**Task Data**:
```python
{
    'customer_email': str,      # Required
    'amount': float,            # Required
    'description': str,         # Required
    'items': list,              # Optional
    'due_date': str             # Optional
}
```

**Example**:
```python
invoice_skill.execute({
    'customer_email': 'client@example.com',
    'amount': 5000.00,
    'description': 'Consulting services - Q1 2026'
})
```

### ReplySkill

**Purpose**: Generate and send message replies

**Task Data**:
```python
{
    'platform': str,            # Required: 'email', 'instagram', 'facebook'
    'recipient': str,           # Required
    'message': str,             # Required: Reply content
    'original_message': str,    # Optional: For context
    'require_approval': bool    # Optional: Default True
}
```

### ClassificationSkill

**Purpose**: Classify tasks by priority, type, and urgency

**Task Data**:
```python
{
    'content': str,             # Required: Content to classify
    'subject': str,             # Optional
    'sender': str,              # Optional
    'metadata': dict            # Optional
}
```

**Returns**:
```python
{
    'priority': 'high' | 'medium' | 'low',
    'task_type': 'invoice' | 'reply' | 'social_post' | etc.,
    'urgency': 'urgent' | 'high' | 'normal' | 'low',
    'suggested_action': str,
    'requires_approval': bool,
    'auto_reply_eligible': bool
}
```

### CEOBriefingSkill

**Purpose**: Generate weekly/monthly business briefings

**Task Data**:
```python
{
    'period': str,              # Optional: 'weekly', 'monthly', 'custom'
    'start_date': str,          # Optional: ISO format
    'end_date': str             # Optional: ISO format
}
```

**Returns**: Briefing file in `Briefings/` folder with metrics:
- Revenue and invoices
- Tasks completed/pending
- Social media activity
- Email processing
- Recommendations

### SummarySkill

**Purpose**: Summarize content and conversations

**Task Data**:
```python
{
    'content': str,             # Required
    'summary_type': str,        # Optional: 'brief', 'detailed', 'bullet_points'
    'max_length': int           # Optional: Max summary length
}
```

### AuditSkill

**Purpose**: Audit logging and compliance

**Operations**:
- `log`: Log audit entry
- `query`: Query audit logs
- `report`: Generate audit report

**Task Data**:
```python
{
    'operation': str,           # Required: 'log', 'query', 'report'
    'action': str,              # For 'log' operation
    'details': dict,            # For 'log' operation
    'date_range': dict          # For 'query'/'report'
}
```

## Creating Custom Skills

### Step 1: Create Skill File

Create `skills/your_skill_name_skill.py`:

```python
from skills.base_skill import BaseSkill
from typing import Dict, Any

class YourSkillNameSkill(BaseSkill):
    def __init__(self, vault_path: str, orchestrator=None):
        super().__init__(
            vault_path=vault_path,
            orchestrator=orchestrator,
            name="YourSkillName",
            description="What your skill does",
            version="1.0.0"
        )

    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        # Validate input
        is_valid, error_msg = self.validate_task_data(
            task_data,
            ['required_field1', 'required_field2']
        )
        if not is_valid:
            return {
                'success': False,
                'error': error_msg,
                'message': 'Validation failed'
            }

        try:
            # Your skill logic here
            result = self._do_something(task_data)

            # Log the action
            self.log_action('action_name', {
                'param1': task_data['param1']
            })

            return {
                'success': True,
                'message': 'Operation completed',
                'data': result
            }

        except Exception as e:
            self.logger.error(f'Error: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': 'Operation failed'
            }
```

### Step 2: Auto-Discovery

The skill will be automatically discovered and registered when you call:

```python
registry.auto_discover_skills()
```

## Integration Patterns

### Pattern 1: Task Processing

```python
def process_needs_action(self):
    for task_file in self.needs_action.glob('*.md'):
        # Parse task
        task_type = self._extract_task_type(task_file)
        task_data = self._parse_task_data(task_file)

        # Get appropriate skill
        skill = self.skill_registry.get_skill_by_task_type(task_type)

        if skill:
            result = skill.execute(task_data)
            if result['success']:
                self._move_to_done(task_file)
```

### Pattern 2: Approval Workflow

```python
def process_approvals(self):
    for approval_file in self.approved.glob('*.md'):
        # Parse approval
        task_data = self._parse_approval(approval_file)

        # Execute approved action
        result = self.skill_registry.execute_skill(
            task_data['skill_name'],
            task_data
        )
```

### Pattern 3: Scheduled Tasks

```python
def scheduled_ceo_briefing(self):
    briefing_skill = self.skill_registry.get_skill('CEOBriefing')
    result = briefing_skill.execute({'period': 'weekly'})

    if result['success']:
        self.logger.info(f"Briefing created: {result['data']['filename']}")
```

## Testing

Run the demo to test all skills:

```bash
python demo_skills.py
```

Check outputs:
- `AI_Employee_Vault/Generated_Images/` - AI images
- `AI_Employee_Vault/Pending_Approval/` - Approval requests
- `AI_Employee_Vault/Briefings/` - CEO briefings
- `AI_Employee_Vault/Logs/` - Audit trail

## Best Practices

1. **Always validate input**: Use `validate_task_data()` for required fields
2. **Log all actions**: Use `log_action()` for audit trail
3. **Handle errors gracefully**: Return proper error dictionaries
4. **Use approval workflow**: For sensitive operations (payments, posts)
5. **Keep skills focused**: One skill = one responsibility
6. **Document task_data format**: Clear docstrings for execute() method

## Troubleshooting

### Skill not found
- Check filename ends with `_skill.py`
- Verify class inherits from `BaseSkill`
- Call `registry.auto_discover_skills()`

### Import errors
- Ensure `skills/` folder has `__init__.py`
- Check Python path includes project root

### Execution errors
- Check logs in `AI_Employee_Vault/Logs/`
- Verify task_data has required fields
- Test skill individually before integration

## Gold Tier Features

✅ Modular skill architecture
✅ Auto-discovery and registration
✅ AI image generation integration
✅ Social media posting (Facebook/Instagram)
✅ Approval workflow system
✅ Comprehensive audit logging
✅ CEO briefing generation
✅ Task classification engine
✅ Type hints and documentation
✅ Production-ready error handling

## Next Steps

1. Run `python demo_skills.py` to verify installation
2. Integrate with your orchestrator using the examples
3. Create custom skills for your specific needs
4. Configure image generation API (OpenAI DALL-E, Stable Diffusion)
5. Test approval workflow end-to-end

---

**Version**: 1.0.0
**Author**: AI Employee Gold Tier Project
**License**: MIT
