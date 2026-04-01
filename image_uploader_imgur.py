"""
Image Upload Helper - Imgur Version
Uploads images to Imgur for Instagram compatibility
"""

import requests
import base64
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

def upload_image_to_imgur(image_path: str) -> str:
    """
    Upload image to Imgur and get public URL

    Args:
        image_path: Path to local image file

    Returns:
        Public URL of uploaded image, or None if failed
    """
    # Imgur anonymous upload (no API key needed for basic usage)
    # For production, get client ID from: https://api.imgur.com/oauth2/addclient
    client_id = os.getenv('IMGUR_CLIENT_ID', 'c9a6efb3d7932fd')  # Default anonymous client

    try:
        # Read image and encode to base64
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')

        # Upload to Imgur
        url = 'https://api.imgur.com/3/image'
        headers = {
            'Authorization': f'Client-ID {client_id}'
        }
        payload = {
            'image': image_data,
            'type': 'base64'
        }

        print(f'[INFO] Uploading to Imgur...')
        response = requests.post(url, headers=headers, data=payload, timeout=30)

        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                image_url = result['data']['link']
                print(f'[OK] Image uploaded to Imgur: {image_url}')
                print(f'[DEBUG] Delete hash: {result["data"]["deletehash"]}')
                return image_url
            else:
                print(f'[ERROR] Upload failed: {result}')
                return None
        else:
            print(f'[ERROR] Upload failed with status {response.status_code}')
            print(f'[ERROR] Response: {response.text}')
            return None

    except Exception as e:
        print(f'[ERROR] Error uploading image: {e}')
        return None


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print('Usage: python image_uploader_imgur.py <image_path>')
        print('Example: python image_uploader_imgur.py "AI_Employee_Vault/Generated_Images/invoice.png"')
        sys.exit(1)

    image_path = sys.argv[1]

    if not Path(image_path).exists():
        print(f'ERROR: Image not found: {image_path}')
        sys.exit(1)

    print(f'Uploading image: {image_path}')
    url = upload_image_to_imgur(image_path)

    if url:
        print(f'Public URL: {url}')
    else:
        print('Upload failed')
