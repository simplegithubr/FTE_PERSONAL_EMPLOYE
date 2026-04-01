"""
Facebook Graph API Helper
Posts to Facebook Page using Graph API (no browser needed)
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def post_to_facebook_page(content: str, image_url: str = None) -> dict:
    """
    Post to Facebook Page using Graph API

    Args:
        content: Post text content
        image_url: Optional image URL (publicly accessible)

    Returns:
        dict with success status and result
    """
    try:
        page_id = os.getenv('FACEBOOK_PAGE_ID')
        access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')  # Same token for FB and IG

        if not page_id or not access_token:
            return {
                'success': False,
                'error': 'Facebook Page ID or Access Token not configured in .env'
            }

        # Graph API endpoint
        url = f'https://graph.facebook.com/v18.0/{page_id}/feed'

        # Prepare payload
        payload = {
            'message': content,
            'access_token': access_token
        }

        # Add image if provided
        if image_url:
            payload['link'] = image_url

        # Make API request
        response = requests.post(url, data=payload, timeout=30)

        if response.status_code == 200:
            result = response.json()
            return {
                'success': True,
                'post_id': result.get('id'),
                'message': 'Posted to Facebook successfully'
            }
        else:
            error_data = response.json()
            return {
                'success': False,
                'error': error_data.get('error', {}).get('message', 'Unknown error'),
                'status_code': response.status_code
            }

    except requests.Timeout:
        return {
            'success': False,
            'error': 'Request timeout (30s)'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def check_facebook_api_configured() -> bool:
    """Check if Facebook Graph API is configured"""
    page_id = os.getenv('FACEBOOK_PAGE_ID')
    access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')
    return bool(page_id and access_token)


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print('Usage:')
        print('  python facebook_graph_api.py test')
        print('  python facebook_graph_api.py post "Your message here"')
        print('  python facebook_graph_api.py post "Your message" "https://image-url.com/image.jpg"')
        sys.exit(1)

    command = sys.argv[1]

    if command == 'test':
        if check_facebook_api_configured():
            print('✅ Facebook Graph API is configured')
            print(f'Page ID: {os.getenv("FACEBOOK_PAGE_ID")}')
        else:
            print('❌ Facebook Graph API not configured')
            print('Please set FACEBOOK_PAGE_ID and INSTAGRAM_ACCESS_TOKEN in .env')

    elif command == 'post':
        if len(sys.argv) < 3:
            print('Usage: python facebook_graph_api.py post "Your message"')
            sys.exit(1)

        message = sys.argv[2]
        image_url = sys.argv[3] if len(sys.argv) > 3 else None

        print(f'Posting to Facebook Page...')
        print(f'Message: {message[:50]}...')
        if image_url:
            print(f'Image: {image_url}')

        result = post_to_facebook_page(message, image_url)

        if result['success']:
            print(f'✅ Posted successfully!')
            print(f'Post ID: {result.get("post_id")}')
        else:
            print(f'❌ Post failed: {result.get("error")}')

    else:
        print(f'Unknown command: {command}')
        sys.exit(1)
