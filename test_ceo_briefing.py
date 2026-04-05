"""
Simple Test: CEO Briefing Generation
Non-interactive test script
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

load_dotenv()

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ceo_briefing_weekly import WeeklyCEOBriefing

def test_ceo_briefing():
    """Test CEO briefing generation"""
    print("\n" + "="*60)
    print("Testing: Weekly CEO Briefing Generation")
    print("="*60 + "\n")

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')

    # Check if vault exists
    if not Path(vault_path).exists():
        print(f"Creating vault directory: {vault_path}")
        Path(vault_path).mkdir(exist_ok=True)

    # Create required folders
    folders = ['CEO_Briefings', 'Social_Media', 'Email', 'Done', 'Needs_Action']
    for folder in folders:
        folder_path = Path(vault_path) / folder
        if not folder_path.exists():
            print(f"Creating folder: {folder}")
            folder_path.mkdir(exist_ok=True)

    print(f"\nVault Path: {vault_path}")
    print(f"Generating briefing for current week...\n")

    try:
        briefing_gen = WeeklyCEOBriefing(vault_path)
        briefing = briefing_gen.generate_briefing()

        print("✅ CEO Briefing Generated Successfully!")
        print(f"\nLocation: {vault_path}/CEO_Briefings/")

        # Find the generated file
        briefing_folder = Path(vault_path) / 'CEO_Briefings'
        briefing_files = list(briefing_folder.glob('*.md'))

        if briefing_files:
            latest_briefing = max(briefing_files, key=lambda p: p.stat().st_mtime)
            print(f"File: {latest_briefing.name}")
            print(f"\nPreview (first 1000 chars):")
            print("-" * 60)
            print(briefing[:1000])
            print("-" * 60)

        print("\n✅ Test Passed!")
        return True

    except Exception as e:
        print(f"\n❌ Test Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = test_ceo_briefing()
    sys.exit(0 if success else 1)
