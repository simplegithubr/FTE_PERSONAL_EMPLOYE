"""
Image Upload Helper - Cloudinary
Professional CDN service that Instagram accepts
"""

import requests
import base64
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

def upload_image_to_cloudinary(image_path: str) -> str:
    """
    Upload image to Cloudinary (Instagram-compatible)

    Get free account at: https://cloudinary.com/users/register/free
    Add to .env:
    CLOUDINARY_CLOUD_NAME=your_cloud_name
    CLOUDINARY_API_KEY=your_api_key
    CLOUDINARY_API_SECRET=your_api_secret

    Args:
        image_path: Path to local image file

    Returns:
        Direct HTTPS URL, or None if failed
    """
    cloud_name = os.getenv('CLOUDINARY_CLOUD_NAME')
    api_key = os.getenv('CLOUDINARY_API_KEY')
    api_secret = os.getenv('CLOUDINARY_API_SECRET')

    if not all([cloud_name, api_key, api_secret]):
        print('[ERROR] Cloudinary credentials not configured')
        print('Get free account: https://cloudinary.com/users/register/free')
        print('Add to .env: CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET')
        return None

    try:
        print(f'[INFO] Uploading to Cloudinary...')

        url = f'https://api.cloudinary.com/v1_1/{cloud_name}/image/upload'

        with open(image_path, 'rb') as f:
            files = {
                'file': f
            }
            data = {
                'api_key': api_key,
                'upload_preset': 'ml_default',  # Use unsigned preset
                'timestamp': str(int(__import__('time').time()))
            }

            # Generate signature
            import hashlib
            params_str = f"timestamp={data['timestamp']}&upload_preset=ml_default{api_secret}"
            signature = hashlib.sha1(params_str.encode()).hexdigest()
            data['signature'] = signature

            response = requests.post(url, files=files, data=data, timeout=60)

            if response.status_code == 200:
                result = response.json()
                image_url = result['secure_url']  # HTTPS URL
                print(f'[OK] Image uploaded: {image_url}')
                print(f'[DEBUG] Public ID: {result["public_id"]}')
                return image_url
            else:
                print(f'[ERROR] Upload failed: {response.status_code}')
                print(f'[ERROR] Response: {response.text}')
                return None

    except Exception as e:
        print(f'[ERROR] Error: {e}')
        return None


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print('Usage: python image_uploader_cloudinary.py <image_path>')
        sys.exit(1)

    image_path = sys.argv[1]

    if not Path(image_path).exists():
        print(f'ERROR: Image not found: {image_path}')
        sys.exit(1)

    url = upload_image_to_cloudinary(image_path)

    if url:
        print(f'Direct URL: {url}')
    else:
        print('Upload failed - check Cloudinary credentials in .env')
