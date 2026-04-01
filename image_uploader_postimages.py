"""
Image Upload Helper - Postimages.org
Instagram-compatible image hosting
"""

import requests
from pathlib import Path
import os

def upload_image_to_postimages(image_path: str) -> str:
    """
    Upload image to postimages.org (Instagram-compatible)

    Args:
        image_path: Path to local image file

    Returns:
        Direct image URL, or None if failed
    """
    try:
        print(f'[INFO] Uploading to Postimages.org...')

        # Postimages.org upload endpoint
        url = 'https://postimages.org/json/rr'

        with open(image_path, 'rb') as f:
            files = {
                'file': (Path(image_path).name, f, 'image/png')
            }
            data = {
                'upload_session': '',
                'numfiles': '1',
                'gallery': '',
                'ui': 'plain'
            }

            response = requests.post(url, files=files, data=data, timeout=60)

            if response.status_code == 200:
                result = response.json()

                if result.get('status') == 'OK':
                    # Get direct image URL
                    image_url = result['url']
                    print(f'[OK] Image uploaded: {image_url}')
                    return image_url
                else:
                    print(f'[ERROR] Upload failed: {result}')
                    return None
            else:
                print(f'[ERROR] Upload failed with status {response.status_code}')
                return None

    except Exception as e:
        print(f'[ERROR] Error uploading: {e}')
        return None


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print('Usage: python image_uploader_postimages.py <image_path>')
        sys.exit(1)

    image_path = sys.argv[1]

    if not Path(image_path).exists():
        print(f'ERROR: Image not found: {image_path}')
        sys.exit(1)

    url = upload_image_to_postimages(image_path)

    if url:
        print(f'Direct URL: {url}')
    else:
        print('Upload failed')
