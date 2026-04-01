"""
Image Upload Helper
Uploads images to catbox.moe for public URL access (Instagram-compatible)
"""

import requests
from pathlib import Path
import os

def upload_image_to_catbox(image_path: str) -> str:
    """
    Upload image to catbox.moe (free, no API key needed, Instagram-compatible)

    Args:
        image_path: Path to local image file

    Returns:
        Direct HTTPS URL, or None if failed
    """
    try:
        print(f'[INFO] Uploading to catbox.moe...')

        url = 'https://catbox.moe/user/api.php'

        with open(image_path, 'rb') as f:
            files = {
                'fileToUpload': (Path(image_path).name, f, 'image/png')
            }
            data = {
                'reqtype': 'fileupload'
            }

            response = requests.post(url, files=files, data=data, timeout=60)

            if response.status_code == 200:
                image_url = response.text.strip()
                if image_url.startswith('http'):
                    print(f'[OK] Image uploaded: {image_url}')
                    return image_url
                else:
                    print(f'[ERROR] Invalid response: {image_url}')
                    return None
            else:
                print(f'[ERROR] Upload failed: {response.status_code}')
                return None

    except Exception as e:
        print(f'[ERROR] Error: {e}')
        return None


# Alias for backward compatibility
upload_image_to_imgbb = upload_image_to_catbox


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print('Usage: python image_uploader.py <image_path>')
        print('Example: python image_uploader.py "AI_Employee_Vault/Generated_Images/invoice.png"')
        sys.exit(1)

    image_path = sys.argv[1]

    if not Path(image_path).exists():
        print(f'ERROR: Image not found: {image_path}')
        sys.exit(1)

    print(f'Uploading image: {image_path}')
    url = upload_image_to_imgbb(image_path)

    if url:
        print(f'Public URL: {url}')
    else:
        print('Upload failed')
