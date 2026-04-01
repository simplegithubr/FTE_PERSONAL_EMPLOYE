"""
Image Generation Skill
Generates AI images for social media posts and other content
"""
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
import hashlib
try:
    from skills.base_skill import BaseSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill


class ImageGenerationSkill(BaseSkill):
    """Skill for generating AI images using image generation APIs"""

    def __init__(self, vault_path: str, orchestrator=None):
        super().__init__(
            vault_path=vault_path,
            orchestrator=orchestrator,
            name="ImageGeneration",
            description="Generate AI images from text prompts",
            version="1.0.0"
        )

        # Setup image storage directory
        self.images_dir = self.vault_path / 'Generated_Images'
        self.images_dir.mkdir(parents=True, exist_ok=True)

    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate an image from a text prompt

        Args:
            task_data: {
                'prompt': str,              # Image generation prompt
                'style': str (optional),    # Image style (realistic, artistic, cartoon, etc.)
                'size': str (optional),     # Image size (1024x1024, 512x512, etc.)
                'filename': str (optional)  # Custom filename
            }

        Returns:
            {
                'success': bool,
                'message': str,
                'data': {
                    'image_path': str,
                    'filename': str,
                    'prompt': str
                }
            }
        """
        # Validate required fields
        is_valid, error_msg = self.validate_task_data(task_data, ['prompt'])
        if not is_valid:
            return {
                'success': False,
                'error': error_msg,
                'message': 'Missing required field: prompt'
            }

        prompt = task_data['prompt']
        style = task_data.get('style', 'realistic')
        size = task_data.get('size', '1024x1024')
        custom_filename = task_data.get('filename')

        try:
            self.logger.info(f'Generating image for prompt: {prompt[:50]}...')

            # Generate filename
            if custom_filename:
                filename = custom_filename
                if not filename.endswith('.png'):
                    filename += '.png'
            else:
                # Create hash-based filename for uniqueness
                prompt_hash = hashlib.md5(prompt.encode()).hexdigest()[:8]
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f'ai_image_{timestamp}_{prompt_hash}.png'

            image_path = self.images_dir / filename

            # TODO: Integrate with actual image generation API
            # Options:
            # 1. DALL-E API (OpenAI)
            # 2. Stable Diffusion API
            # 3. Midjourney API
            # 4. Local Stable Diffusion model
            #
            # For now, create a placeholder that simulates the process
            success = self._generate_image_placeholder(
                prompt=prompt,
                style=style,
                size=size,
                output_path=image_path
            )

            if success:
                # Log the action
                self.log_action('image_generated', {
                    'prompt': prompt,
                    'style': style,
                    'size': size,
                    'filename': filename,
                    'path': str(image_path)
                })

                return {
                    'success': True,
                    'message': f'Image generated successfully: {filename}',
                    'data': {
                        'image_path': str(image_path),
                        'filename': filename,
                        'prompt': prompt,
                        'style': style,
                        'size': size
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'Image generation failed',
                    'message': 'Failed to generate image'
                }

        except Exception as e:
            self.logger.error(f'Image generation error: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': f'Image generation failed: {str(e)}'
            }

    def _generate_image_placeholder(
        self,
        prompt: str,
        style: str,
        size: str,
        output_path: Path
    ) -> bool:
        """
        Placeholder for actual image generation
        Creates a text file with generation details for now

        In production, replace this with actual API calls to:
        - OpenAI DALL-E: https://platform.openai.com/docs/guides/images
        - Stability AI: https://platform.stability.ai/docs/api-reference
        - Or local Stable Diffusion model

        Args:
            prompt: Image generation prompt
            style: Image style
            size: Image size
            output_path: Where to save the image

        Returns:
            True if successful
        """
        try:
            # Create a placeholder file with generation details
            placeholder_content = f"""AI Image Generation Request
Generated: {datetime.now().isoformat()}

Prompt: {prompt}
Style: {style}
Size: {size}

Status: SIMULATED (Replace with actual API integration)

To integrate real image generation:
1. Install: pip install openai pillow
2. Set OPENAI_API_KEY in environment
3. Uncomment the API code below

# Example OpenAI DALL-E integration:
# from openai import OpenAI
# client = OpenAI()
# response = client.images.generate(
#     model="dall-e-3",
#     prompt=prompt,
#     size=size,
#     quality="standard",
#     n=1,
# )
# image_url = response.data[0].url
# # Download and save image_url to output_path
"""

            # Save placeholder
            with open(output_path.with_suffix('.txt'), 'w', encoding='utf-8') as f:
                f.write(placeholder_content)

            self.logger.info(f'Created image placeholder: {output_path.name}')
            return True

        except Exception as e:
            self.logger.error(f'Failed to create placeholder: {e}')
            return False

    def generate_social_media_image(
        self,
        prompt: str,
        platform: str = 'instagram'
    ) -> Dict[str, Any]:
        """
        Generate an image optimized for social media platforms

        Args:
            prompt: Image generation prompt
            platform: Social media platform (instagram, facebook, twitter)

        Returns:
            Result dictionary with image path
        """
        # Platform-specific sizes
        platform_sizes = {
            'instagram': '1080x1080',  # Square post
            'facebook': '1200x630',    # Landscape
            'twitter': '1200x675',     # Landscape
            'linkedin': '1200x627'     # Landscape
        }

        size = platform_sizes.get(platform.lower(), '1024x1024')

        return self.execute({
            'prompt': prompt,
            'style': 'realistic',
            'size': size
        })


if __name__ == "__main__":
    # Test the image generation skill
    import os

    # Use actual vault path instead of temporary directory
    vault_path = r"E:\Personal AI Employee Hackathon 0\AI_Employee_Vault"

    print("Testing Image Generation Skill...")
    print("-" * 50)
    print(f"Using vault path: {vault_path}")

    # Create required directories if they don't exist
    os.makedirs(os.path.join(vault_path, "Generated_Images"), exist_ok=True)
    os.makedirs(os.path.join(vault_path, "Logs"), exist_ok=True)

    skill = ImageGenerationSkill(vault_path=vault_path)

    # Test cases
    test_cases = [
        {
            'prompt': 'A modern office workspace with natural lighting and plants',
            'style': 'realistic',
            'size': '1024x1024'
        },
        {
            'prompt': 'Abstract digital art representing artificial intelligence',
            'style': 'artistic',
            'size': '512x512'
        },
        {
            'prompt': 'Professional business team collaborating on a project',
            'style': 'realistic',
            'filename': 'team_collaboration.png'
        }
    ]

    for i, task_data in enumerate(test_cases, 1):
        print(f"\nTest {i}:")
        print(f"Prompt: {task_data['prompt'][:50]}...")
        print(f"Style: {task_data.get('style', 'realistic')}")
        print(f"Size: {task_data.get('size', '1024x1024')}")

        result = skill.execute(task_data)

        if result['success']:
            data = result['data']
            print(f"Status: SUCCESS")
            print(f"Filename: {data['filename']}")
            print(f"Image Path: {data['image_path']}")
        else:
            print(f"Status: FAILED")
            print(f"Error: {result['error']}")

    print("\n" + "-" * 50)

    # Test social media image generation
    print("\nTest 4: Social Media Image (Instagram)")
    social_result = skill.generate_social_media_image(
        prompt='Beautiful sunset over mountains',
        platform='instagram'
    )

    if social_result['success']:
        print(f"Status: SUCCESS")
        print(f"Filename: {social_result['data']['filename']}")
        print(f"Size: {social_result['data']['size']}")
    else:
        print(f"Status: FAILED")
        print(f"Error: {social_result['error']}")

    print("\n" + "-" * 50)

    # Check created files
    images_dir = os.path.join(vault_path, "Generated_Images")
    image_files = [f for f in os.listdir(images_dir) if f.endswith('.txt')]
    print(f"\nCreated {len(image_files)} image placeholder(s) in /Generated_Images")

    if image_files:
        print("\nGenerated files (last 5):")
        for file in sorted(image_files)[-5:]:
            print(f"  - {file}")

    print("\nNote: This is a placeholder implementation.")
    print("Integrate with DALL-E, Stable Diffusion, or Midjourney API for production.")
    print("\nAll tests completed!")
