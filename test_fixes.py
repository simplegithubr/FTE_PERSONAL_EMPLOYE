"""
Quick Test Script - Validate Instagram & LinkedIn Fixes
"""
import os
from dotenv import load_dotenv

load_dotenv()

def test_instagram_config():
    """Test Instagram configuration"""
    print("\n" + "="*60)
    print("INSTAGRAM CONFIGURATION TEST")
    print("="*60)

    account_id = os.getenv('INSTAGRAM_BUSINESS_ACCOUNT_ID')
    access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')
    imgbb_key = os.getenv('IMGBB_API_KEY')

    if account_id:
        print(f"✅ INSTAGRAM_BUSINESS_ACCOUNT_ID: {account_id}")
    else:
        print("❌ INSTAGRAM_BUSINESS_ACCOUNT_ID: NOT SET")

    if access_token:
        print(f"✅ INSTAGRAM_ACCESS_TOKEN: {access_token[:20]}...")
    else:
        print("❌ INSTAGRAM_ACCESS_TOKEN: NOT SET")

    if imgbb_key:
        print(f"✅ IMGBB_API_KEY: {imgbb_key[:20]}...")
    else:
        print("❌ IMGBB_API_KEY: NOT SET")
        print("   Get free key from: https://api.imgbb.com/")

    # Test Graph API
    try:
        from instagram_graph_api_simple import check_instagram_configured
        if check_instagram_configured():
            print("\n✅ Instagram Graph API is properly configured")
            return True
        else:
            print("\n❌ Instagram Graph API configuration incomplete")
            return False
    except Exception as e:
        print(f"\n❌ Error testing Instagram: {e}")
        return False

def test_linkedin_config():
    """Test LinkedIn configuration"""
    print("\n" + "="*60)
    print("LINKEDIN CONFIGURATION TEST")
    print("="*60)

    email = os.getenv('LINKEDIN_EMAIL')
    password = os.getenv('LINKEDIN_PASSWORD')

    if email:
        print(f"✅ LINKEDIN_EMAIL: {email}")
    else:
        print("❌ LINKEDIN_EMAIL: NOT SET")

    if password:
        print(f"✅ LINKEDIN_PASSWORD: {'*' * len(password)}")
    else:
        print("❌ LINKEDIN_PASSWORD: NOT SET")

    if email and password:
        print("\n✅ LinkedIn credentials are configured")
        return True
    else:
        print("\n❌ LinkedIn credentials incomplete")
        return False

def main():
    print("\n" + "="*60)
    print("TESTING INSTAGRAM & LINKEDIN FIXES")
    print("="*60)

    instagram_ok = test_instagram_config()
    linkedin_ok = test_linkedin_config()

    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)

    if instagram_ok:
        print("✅ Instagram: Ready to post")
        print("   - Images will be auto-uploaded to imgbb")
        print("   - Posts will use Graph API")
    else:
        print("❌ Instagram: Configuration needed")

    if linkedin_ok:
        print("✅ LinkedIn: Ready to post")
        print("   - Browser automation configured")
        print("   - Session will be saved")
    else:
        print("❌ LinkedIn: Configuration needed")

    print("\n" + "="*60)
    print("NEXT STEPS")
    print("="*60)

    if instagram_ok and linkedin_ok:
        print("✅ All systems ready!")
        print("\nTo test:")
        print("  1. Run: python orchestrator_gold.py")
        print("  2. Create test posts in /Approved folder")
        print("  3. Monitor logs for success messages")
    else:
        print("⚠️  Fix configuration issues above first")

    print("\n")

if __name__ == '__main__':
    main()
