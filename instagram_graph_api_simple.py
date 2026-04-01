"""
Instagram Graph API - Simple Direct Integration
Posts to Instagram Business Account using Graph API (no MCP server needed)
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def post_to_instagram(image_url: str, caption: str) -> dict:
    """
    Post to Instagram using Graph API directly

    Args:
        image_url: Publicly accessible image URL (HTTPS)
        caption: Post caption text

    Returns:
        dict with success status and result
    """
    try:
        account_id = os.getenv('INSTAGRAM_BUSINESS_ACCOUNT_ID')
        access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')

        if not account_id or not access_token:
            return {
                'success': False,
                'error': 'Instagram Business Account ID or Access Token not configured in .env'
            }

        # Validate image URL
        if not image_url or not image_url.startswith(('http://', 'https://')):
            return {
                'success': False,
                'error': f'Invalid image URL (must be public HTTP/HTTPS URL): {image_url}'
            }

        print(f"[DEBUG] Posting to Instagram Business Account: {account_id}")
        print(f"[DEBUG] Image URL: {image_url}")
        print(f"[DEBUG] Caption length: {len(caption)} chars")

        # Step 1: Create media container
        container_url = f'https://graph.facebook.com/v21.0/{account_id}/media'
        container_params = {
            'image_url': image_url,
            'caption': caption,
            'access_token': access_token
        }

        print(f"[DEBUG] Creating media container...")

        container_response = requests.post(container_url, data=container_params, timeout=30)

        if container_response.status_code != 200:
            error_data = container_response.json()
            error_msg = error_data.get('error', {}).get('message', 'Failed to create media container')
            print(f"[ERROR] Container creation failed: {error_msg}")
            print(f"[ERROR] Response: {error_data}")
            return {
                'success': False,
                'error': error_msg,
                'status_code': container_response.status_code,
                'details': error_data
            }

        container_id = container_response.json().get('id')
        print(f"[DEBUG] Media container created: {container_id}")

        # Step 2: Publish the media container
        print(f"[DEBUG] Publishing media container...")
        publish_url = f'https://graph.facebook.com/v21.0/{account_id}/media_publish'
        publish_params = {
            'creation_id': container_id,
            'access_token': access_token
        }

        publish_response = requests.post(publish_url, data=publish_params, timeout=30)

        if publish_response.status_code == 200:
            result = publish_response.json()
            print(f"[DEBUG] Media published successfully: {result.get('id')}")
            return {
                'success': True,
                'mediaId': result.get('id'),
                'message': 'Posted to Instagram successfully'
            }
        else:
            error_data = publish_response.json()
            error_msg = error_data.get('error', {}).get('message', 'Failed to publish media')
            print(f"[ERROR] Publish failed: {error_msg}")
            print(f"[ERROR] Response: {error_data}")
            return {
                'success': False,
                'error': error_msg,
                'status_code': publish_response.status_code,
                'details': error_data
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


def check_instagram_configured() -> bool:
    """Check if Instagram Graph API is configured"""
    account_id = os.getenv('INSTAGRAM_BUSINESS_ACCOUNT_ID')
    access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')
    return bool(account_id and access_token)


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print('Usage:')
        print('  python instagram_graph_api_simple.py test')
        print('  python instagram_graph_api_simple.py post <image_url> <caption>')
        sys.exit(1)

    command = sys.argv[1]

    if command == 'test':
        if check_instagram_configured():
            print('[OK] Instagram Graph API is configured')
            print(f'Account ID: {os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID")}')
        else:
            print('[ERROR] Instagram Graph API not configured')
            print('Please set INSTAGRAM_BUSINESS_ACCOUNT_ID and INSTAGRAM_ACCESS_TOKEN in .env')

    elif command == 'post':
        if len(sys.argv) < 4:
            print('Usage: python instagram_graph_api_simple.py post <image_url> <caption>')
            sys.exit(1)

        image_url = sys.argv[2]
        caption = sys.argv[3]

        print('Posting to Instagram...')
        print(f'Image: {image_url}')
        print(f'Caption length: {len(caption)} chars')

        result = post_to_instagram(image_url, caption)

        if result['success']:
            print('[OK] Posted successfully!')
            print(f'Media ID: {result.get("mediaId")}')
        else:
            print(f'[ERROR] Post failed: {result.get("error")}')

    else:
        print(f'Unknown command: {command}')
        sys.exit(1)
