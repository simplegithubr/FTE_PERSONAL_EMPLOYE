# ImgBB API Key Setup Instructions

## Step 1: Get Free API Key

1. Visit: https://api.imgbb.com/
2. Click "Get API Key" or "Sign Up"
3. Create free account (email + password)
4. After login, you'll see your API key
5. Copy the API key (looks like: `abc123def456ghi789...`)

## Step 2: Update .env File

1. Open: `E:\Personal AI Employee Hackathon 0\.env`
2. Find line 70: `IMGBB_API_KEY=your_api_key_here`
3. Replace with: `IMGBB_API_KEY=<your_actual_key>`
4. Save file

## Step 3: Test

Run this command to test:
```bash
python image_uploader.py "AI_Employee_Vault\Generated_Images\invoice_INV-2026-TEST_20260330_212702.png"
```

You should see: `[OK] Image uploaded: https://i.ibb.co/...`

## Why ImgBB?

- Instagram Graph API requires public HTTPS URLs
- Local file paths don't work
- ImgBB provides free image hosting
- No credit card required
- Unlimited uploads on free tier

## After Setup

Once API key is configured, the full automation will work:
1. Invoice email sent → Auto-detect
2. Generate invoice image → Auto-generate
3. Upload to ImgBB → Auto-upload
4. Post to Instagram → Auto-post

**No manual steps required!**
