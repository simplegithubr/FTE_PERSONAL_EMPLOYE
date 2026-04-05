# Fixes Applied - Instagram & LinkedIn Issues

## Date: 2026-03-31

## Issues Fixed

### 1. Instagram Error: "Only photo or video can be accepted as media type"

**Root Cause**: Local file paths were being passed to Instagram Graph API instead of public URLs.

**Fixes Applied**:
- ✅ Added validation to check if image file exists before uploading
- ✅ Improved error handling when image upload fails
- ✅ Added check for IMGBB_API_KEY and helpful error message
- ✅ Better URL validation (checks for http:// or https://)
- ✅ Added detailed logging of image processing steps
- ✅ Enhanced Instagram Graph API with debug logging

**Files Modified**:
- `orchestrator_gold.py` (lines 1508-1545)
- `instagram_graph_api_simple.py` (added validation and debug logs)

**Requirements**:
- Set `IMGBB_API_KEY` in `.env` file (get free key from https://api.imgbb.com/)
- Ensure `INSTAGRAM_BUSINESS_ACCOUNT_ID` and `INSTAGRAM_ACCESS_TOKEN` are set

### 2. LinkedIn Not Posting

**Root Cause**: 
- Selector issues with LinkedIn's dynamic UI
- Insufficient error logging
- Missing credentials validation

**Fixes Applied**:
- ✅ Improved browser launch configuration with better user agent
- ✅ Added multiple selector fallbacks for "Start a post" button
- ✅ Enhanced logging throughout the posting process
- ✅ Added screenshot capture for debugging
- ✅ Better error messages and traceback logging
- ✅ Credentials validation in orchestrator

**Files Modified**:
- `linkedin_poster.py` (lines 103-175)
- `orchestrator_gold.py` (lines 1394-1410)

**Requirements**:
- Set `LINKEDIN_EMAIL` and `LINKEDIN_PASSWORD` in `.env` file

## Testing Instructions

### Test Instagram Posting

1. **Verify Configuration**:
```bash
python instagram_graph_api_simple.py test
```

2. **Test with Sample Image**:
```bash
# Upload a local image first
python image_uploader.py "path/to/image.jpg"

# Or test with public URL
python instagram_graph_api_simple.py post "https://i.imgur.com/example.jpg" "Test caption"
```

3. **Check Logs**:
- Look for `[DEBUG]` messages showing image URL validation
- Verify image upload success messages
- Check for any API errors with details

### Test LinkedIn Posting

1. **Create Test Draft**:
```bash
python linkedin_poster.py draft
```

2. **Move to Approved and Process**:
```bash
python linkedin_poster.py post
```

3. **Check Logs**:
- Screenshots will be saved in `AI_Employee_Vault/Logs/`
- Look for selector success messages
- Verify browser is launching correctly

### Test Full Orchestrator

1. **Run Orchestrator**:
```bash
python orchestrator_gold.py
```

2. **Monitor Logs**:
- Watch for Instagram post processing messages
- Check LinkedIn post processing messages
- Verify images are being uploaded correctly

## Expected Behavior

### Instagram
- ✅ Local images automatically uploaded to imgbb
- ✅ Public URLs validated before posting
- ✅ Clear error messages if configuration missing
- ✅ Detailed debug logs for troubleshooting

### LinkedIn
- ✅ Browser launches with proper configuration
- ✅ Multiple selector attempts for reliability
- ✅ Screenshots saved for debugging
- ✅ Clear error messages with traceback

## Common Issues & Solutions

### Instagram: "IMGBB_API_KEY not set"
**Solution**: Get free API key from https://api.imgbb.com/ and add to `.env`:
```
IMGBB_API_KEY=your_key_here
```

### Instagram: "Invalid image URL"
**Solution**: Ensure image URLs start with http:// or https://. Local paths will be auto-uploaded if IMGBB_API_KEY is set.

### LinkedIn: "Could not find 'Start a post' button"
**Solution**: 
- Check screenshots in Logs folder
- LinkedIn may have changed UI - update selectors if needed
- Ensure you're logged in (session saved in linkedin_session folder)

### LinkedIn: "Credentials not configured"
**Solution**: Add to `.env`:
```
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password
```

## Next Steps

1. Test both platforms with real posts
2. Monitor logs for any remaining issues
3. Adjust selectors if LinkedIn UI changes
4. Consider adding retry logic for transient failures
