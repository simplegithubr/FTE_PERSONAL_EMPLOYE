"""
Instagram Graph API - Direct Upload Method
Upload image directly to Facebook servers, then post to Instagram
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def upload_and_post_to_instagram(image_path: str, caption: str) -> dict:
    """
    Upload image directly to Facebook and post to Instagram

    This uses a different approach:
    1. Upload image as multipart/form-data
    2. Create media container with uploaded image
    3. Publish to Instagram

    Args:
        image_path: Local path to image file
        caption: Post caption

    Returns:
        dict with success status and result
    """
    try:
        account_id = os.getenv('INSTAGRAM_BUSINESS_ACCOUNT_ID')
        access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')

        if not account_id or not access_token:
            return {
                'success': False,
                'error': 'Instagram credentials not configured'
            }

        print(f"[INFO] Uploading image directly to Facebook...")

        # Method 1: Try multipart upload
        with open(image_path, 'rb') as image_file:
            files = {
                'source': image_file
            }
            data = {
                'caption': caption,
                'access_token': access_token
            }

            # Try direct media upload endpoint
            upload_url = f'https://graph.facebook.com/v21.0/{account_id}/media'

            response = requests.post(upload_url, files=files, data=data, timeout=60)

            if response.status_code == 200:
                result = response.json()
                container_id = result.get('id')

                if container_id:
                    print(f"[OK] Media container created: {container_id}")

                    # Publish the container
                    publish_url = f'https://graph.facebook.com/v21.0/{account_id}/media_publish'
                    publish_data = {
                        'creation_id': container_id,
                        'access_token': access_token
                    }

                    publish_response = requests.post(publish_url, data=publish_data, timeout=30)

                    if publish_response.status_code == 200:
                        publish_result = publish_response.json()
                        return {
                            'success': True,
                            'mediaId': publish_result.get('id'),
                            'message': 'Posted successfully via direct upload'
                        }
                    else:
                        error = publish_response.json()
                        return {
                            'success': False,
                            'error': f"Publish failed: {error.get('error', {}).get('message', 'Unknown error')}"
                        }
            else:
                error = response.json()
                print(f"[ERROR] Upload failed: {error}")
                return {
                    'success': False,
                    'error': error.get('error', {}).get('message', 'Upload failed'),
                    'details': error
                }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 3:
        print('Usage: python instagram_direct_upload.py <image_path> <caption>')
        sys.exit(1)

    image_path = sys.argv[1]
    caption = sys.argv[2]

    result = upload_and_post_to_instagram(image_path, caption)

    if result['success']:
        print(f"[OK] Posted! Media ID: {result.get('mediaId')}")
    else:
        print(f"[ERROR] Failed: {result.get('error')}")
