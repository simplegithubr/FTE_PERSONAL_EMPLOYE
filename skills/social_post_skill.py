"""
Social Media Posting Skill
Posts content to Facebook and Instagram with optional AI-generated images
"""
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import subprocess
try:
    from skills.base_skill import BaseSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill


class SocialPostSkill(BaseSkill):
    """Skill for posting to social media platforms with AI-generated images"""

    def __init__(self, vault_path: str, orchestrator=None):
        super().__init__(
            vault_path=vault_path,
            orchestrator=orchestrator,
            name="SocialPost",
            description="Post content to Facebook and Instagram with AI images",
            version="1.0.0"
        )

        # Get image generation skill from registry if available
        self.image_skill = None
        if orchestrator and hasattr(orchestrator, 'skill_registry'):
            self.image_skill = orchestrator.skill_registry.get_skill('ImageGeneration')

    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Post content to social media platforms

        Args:
            task_data: {
                'platform': str,                    # 'facebook' or 'instagram' or 'both'
                'content': str,                     # Post text content
                'image_prompt': str (optional),     # AI image generation prompt
                'image_path': str (optional),       # Path to existing image
                'require_approval': bool (optional) # Default: True
            }

        Returns:
            {
                'success': bool,
                'message': str,
                'data': {
                    'platform': str,
                    'post_id': str (optional),
                    'image_used': str (optional)
                }
            }
        """
        # Validate required fields
        is_valid, error_msg = self.validate_task_data(task_data, ['platform', 'content'])
        if not is_valid:
            return {
                'success': False,
                'error': error_msg,
                'message': 'Missing required fields: platform and content'
            }

        platform = task_data['platform'].lower()
        content = task_data['content']
        image_prompt = task_data.get('image_prompt')
        image_path = task_data.get('image_path')
        require_approval = task_data.get('require_approval', True)

        # Validate platform
        valid_platforms = ['facebook', 'instagram', 'both']
        if platform not in valid_platforms:
            return {
                'success': False,
                'error': f'Invalid platform: {platform}',
                'message': f'Platform must be one of: {", ".join(valid_platforms)}'
            }

        try:
            self.logger.info(f'Creating social media post for {platform}')

            # Step 1: Generate image if prompt provided
            generated_image_path = None
            if image_prompt and self.image_skill:
                self.logger.info(f'Generating image: {image_prompt[:50]}...')

                image_result = self.image_skill.generate_social_media_image(
                    prompt=image_prompt,
                    platform=platform if platform != 'both' else 'instagram'
                )

                if image_result['success']:
                    generated_image_path = image_result['data']['image_path']
                    self.logger.info(f'Image generated: {generated_image_path}')
                else:
                    self.logger.warning(f'Image generation failed: {image_result.get("error")}')

            # Use generated image or provided image path
            final_image_path = generated_image_path or image_path

            # Step 2: Create approval request or post directly
            if require_approval:
                return self._create_post_approval(
                    platform=platform,
                    content=content,
                    image_path=final_image_path,
                    image_prompt=image_prompt
                )
            else:
                return self._post_directly(
                    platform=platform,
                    content=content,
                    image_path=final_image_path
                )

        except Exception as e:
            self.logger.error(f'Social post error: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': f'Failed to create social media post: {str(e)}'
            }

    def _create_post_approval(
        self,
        platform: str,
        content: str,
        image_path: Optional[str],
        image_prompt: Optional[str]
    ) -> Dict[str, Any]:
        """
        Create an approval request for the social media post

        Args:
            platform: Target platform
            content: Post content
            image_path: Path to image (if any)
            image_prompt: Image generation prompt (if any)

        Returns:
            Result dictionary
        """
        # Create approval request content
        approval_content = f"""## Social Media Post Approval

**Platform**: {platform.title()}
**Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

### Post Content
{content}

"""

        if image_path:
            approval_content += f"""### Image
- **Path**: `{image_path}`
"""
            if image_prompt:
                approval_content += f"- **Generated from prompt**: {image_prompt}\n"

        approval_content += """
### Actions
1. Review the post content and image
2. Move this file to `/Approved` to publish
3. Move to `/Rejected` to cancel

### Post Parameters
```json
{
  "platform": "%s",
  "content": "%s",
  "image_path": "%s"
}
```

## Notes
Add any modifications or feedback here.
""" % (platform, content.replace('"', '\\"'), image_path or '')

        # Create the approval file
        filepath = self.create_approval_request(
            action_type=f'{platform.upper()}_POST',
            content=approval_content,
            priority='medium'
        )

        # Log the action
        self.log_action('social_post_approval_created', {
            'platform': platform,
            'content_preview': content[:100],
            'has_image': bool(image_path),
            'approval_file': filepath.name
        })

        return {
            'success': True,
            'message': f'Social media post approval request created: {filepath.name}',
            'data': {
                'platform': platform,
                'approval_file': str(filepath),
                'image_path': image_path,
                'status': 'pending_approval'
            }
        }

    def _post_directly(
        self,
        platform: str,
        content: str,
        image_path: Optional[str]
    ) -> Dict[str, Any]:
        """
        Post directly to social media without approval

        Args:
            platform: Target platform
            content: Post content
            image_path: Path to image (if any)

        Returns:
            Result dictionary
        """
        platforms_to_post = ['facebook', 'instagram'] if platform == 'both' else [platform]
        results = {}

        for target_platform in platforms_to_post:
            try:
                if target_platform == 'facebook':
                    result = self._post_to_facebook(content, image_path)
                elif target_platform == 'instagram':
                    result = self._post_to_instagram(content, image_path)
                else:
                    result = {'success': False, 'error': 'Unknown platform'}

                results[target_platform] = result

            except Exception as e:
                self.logger.error(f'Failed to post to {target_platform}: {e}')
                results[target_platform] = {'success': False, 'error': str(e)}

        # Check if all posts succeeded
        all_success = all(r.get('success', False) for r in results.values())

        # Log the action
        self.log_action('social_post_published', {
            'platform': platform,
            'content_preview': content[:100],
            'has_image': bool(image_path),
            'results': results
        })

        return {
            'success': all_success,
            'message': f'Posted to {platform}' if all_success else 'Some posts failed',
            'data': {
                'platform': platform,
                'results': results,
                'image_path': image_path
            }
        }

    def _post_to_facebook(self, content: str, image_path: Optional[str]) -> Dict[str, Any]:
        """
        Post to Facebook using facebook_poster.py

        Args:
            content: Post content
            image_path: Path to image

        Returns:
            Result dictionary
        """
        try:
            poster_script = Path(__file__).parent.parent / 'facebook_poster.py'

            if not poster_script.exists():
                return {
                    'success': False,
                    'error': 'facebook_poster.py not found'
                }

            # Build command
            cmd = ['python', str(poster_script), 'post', content]
            if image_path:
                cmd.extend(['--image', image_path])

            # Execute
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.returncode == 0:
                return {
                    'success': True,
                    'message': 'Posted to Facebook successfully'
                }
            else:
                return {
                    'success': False,
                    'error': result.stderr or 'Facebook posting failed'
                }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _post_to_instagram(self, content: str, image_path: Optional[str]) -> Dict[str, Any]:
        """
        Post to Instagram using instagram_poster.py

        Args:
            content: Post content
            image_path: Path to image

        Returns:
            Result dictionary
        """
        try:
            poster_script = Path(__file__).parent.parent / 'instagram_poster.py'

            if not poster_script.exists():
                return {
                    'success': False,
                    'error': 'instagram_poster.py not found'
                }

            # Build command
            cmd = ['python', str(poster_script), 'post', content]
            if image_path:
                cmd.extend(['--image', image_path])

            # Execute
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.returncode == 0:
                return {
                    'success': True,
                    'message': 'Posted to Instagram successfully'
                }
            else:
                return {
                    'success': False,
                    'error': result.stderr or 'Instagram posting failed'
                }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def create_post_with_ai_image(
        self,
        platform: str,
        content: str,
        image_prompt: str,
        require_approval: bool = True
    ) -> Dict[str, Any]:
        """
        Convenience method to create a post with AI-generated image

        Args:
            platform: Target platform (facebook/instagram/both)
            content: Post text content
            image_prompt: Prompt for AI image generation
            require_approval: Whether to require human approval

        Returns:
            Result dictionary
        """
        return self.execute({
            'platform': platform,
            'content': content,
            'image_prompt': image_prompt,
            'require_approval': require_approval
        })


if __name__ == "__main__":
    # Test the social post skill
    import os

    # Use actual vault path instead of temporary directory
    vault_path = r"E:\Personal AI Employee Hackathon 0\AI_Employee_Vault"

    print("Testing Social Post Skill...")
    print("-" * 50)
    print(f"Using vault path: {vault_path}")

    # Create required directories if they don't exist
    os.makedirs(os.path.join(vault_path, "Pending_Approval"), exist_ok=True)
    os.makedirs(os.path.join(vault_path, "Logs"), exist_ok=True)

    skill = SocialPostSkill(vault_path=vault_path)

    # Test cases
    test_posts = [
            {
                'platform': 'facebook',
                'content': 'Excited to announce our new product launch! Check it out at our website.',
                'require_approval': True
            },
            {
                'platform': 'instagram',
                'content': 'Behind the scenes at our office today! #WorkLife #TeamCulture',
                'image_prompt': 'Modern office workspace with team collaboration',
                'require_approval': True
            },
            {
                'platform': 'both',
                'content': 'Happy Friday everyone! Have a great weekend!',
                'require_approval': True
            }
    ]

    for i, post_data in enumerate(test_posts, 1):
        print(f"\nTest {i}:")
        print(f"Platform: {post_data['platform']}")
        print(f"Content: {post_data['content'][:50]}...")
        if 'image_prompt' in post_data:
            print(f"Image Prompt: {post_data['image_prompt']}")
        print(f"Requires Approval: {post_data.get('require_approval', True)}")

        result = skill.execute(post_data)

        if result['success']:
            data = result['data']
            print(f"Status: SUCCESS")
            print(f"Post Status: {data.get('status', 'N/A')}")
            if 'approval_file' in data:
                print(f"Approval File: {data['approval_file']}")
        else:
            print(f"Status: FAILED")
            print(f"Error: {result['error']}")

    print("\n" + "-" * 50)

    # Check created files
    pending_dir = os.path.join(vault_path, "Pending_Approval")
    approval_files = [f for f in os.listdir(pending_dir) if 'POST' in f]
    print(f"\nCreated {len(approval_files)} post approval request(s) in /Pending_Approval")

    if approval_files:
        print("\nPost approval files (last 5):")
        for file in sorted(approval_files)[-5:]:
            print(f"  - {file}")

    print("\nAll tests completed!")
