# Instagram Graph API Setup Guide

Complete guide to setting up Instagram Graph API for automated posting with images.

## Overview

The Instagram Graph API allows you to programmatically post images and videos to Instagram Business accounts. This is the **official, supported method** for Instagram automation.

## Prerequisites

### Required Accounts
1. **Instagram Business or Creator Account**
2. **Facebook Page** (connected to Instagram)
3. **Facebook Developer Account**
4. **Node.js** (v18+)

### Why Graph API?
- ✅ Official Instagram API (no ToS violations)
- ✅ Post images and videos
- ✅ Carousel posts (multiple images)
- ✅ Access to insights and analytics
- ✅ Reliable and stable
- ✅ No session expiration issues

## Step-by-Step Setup

### Step 1: Convert to Instagram Business Account

1. Open Instagram mobile app
2. Go to **Settings** → **Account**
3. Select **Switch to Professional Account**
4. Choose **Business** or **Creator**
5. Complete the setup process

### Step 2: Connect Instagram to Facebook Page

1. Go to your Instagram profile
2. Tap **Edit Profile**
3. Under **Public Business Information**, tap **Page**
4. Select or create a Facebook Page
5. Confirm the connection

### Step 3: Create Facebook App

1. Go to [developers.facebook.com](https://developers.facebook.com)
2. Click **My Apps** → **Create App**
3. Select **Business** as app type
4. Fill in app details:
   - **App Name**: "Kinzas Bazar Instagram Bot"
   - **Contact Email**: Your email
5. Click **Create App**

### Step 4: Add Instagram Graph API Product

1. In your app dashboard, click **Add Product**
2. Find **Instagram Graph API**
3. Click **Set Up**
4. Follow the setup wizard

### Step 5: Get Access Token

#### Option A: Graph API Explorer (Quick Test)

1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Select your app from dropdown
3. Click **Generate Access Token**
4. Grant permissions:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_read_engagement`
   - `pages_show_list`
5. Copy the **User Access Token**

⚠️ **Note**: This token expires in 1-2 hours. For production, use long-lived tokens.

#### Option B: Long-Lived Access Token (Production)

1. Get short-lived token from Graph API Explorer
2. Exchange for long-lived token (60 days):

```bash
curl -X GET "https://graph.facebook.com/v19.0/oauth/access_token?grant_type=fb_exchange_token&client_id=YOUR_APP_ID&client_secret=YOUR_APP_SECRET&fb_exchange_token=SHORT_LIVED_TOKEN"
```

3. Save the `access_token` from response

### Step 6: Get Instagram Business Account ID

1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Use your access token
3. Make this request:

```
GET /me/accounts
```

4. Find your Facebook Page ID in the response
5. Make another request:

```
GET /{PAGE_ID}?fields=instagram_business_account
```

6. Copy the `instagram_business_account.id`

### Step 7: Configure Environment Variables

Add to your `.env` file:

```env
# Instagram Graph API Configuration
INSTAGRAM_ACCESS_TOKEN=your_long_lived_access_token_here
INSTAGRAM_BUSINESS_ACCOUNT_ID=your_instagram_business_account_id_here
```

### Step 8: Install Dependencies

```bash
cd mcp_servers/instagram_mcp
npm install
```

### Step 9: Test Connection

```bash
node server.js test
```

Expected output:
```json
{
  "success": true,
  "account": {
    "id": "123456789",
    "username": "kinzasbazar",
    "name": "Kinzas Bazar",
    "followers_count": 1234,
    "media_count": 56
  }
}
```

## Usage

### Post Single Image

```bash
node server.js post "https://example.com/image.jpg" "Hello! Check out my new handmade art collection."
```

### Post Carousel (Multiple Images)

```bash
node server.js carousel "https://example.com/img1.jpg,https://example.com/img2.jpg" "Check out these beautiful pieces!"
```

### Get Recent Posts

```bash
node server.js recent 10
```

## Integration with Python

### Update instagram_poster.py

Add Graph API support to your existing poster:

```python
import subprocess
import json

def post_with_graph_api(image_url: str, caption: str) -> dict:
    """Post to Instagram using Graph API"""
    try:
        result = subprocess.run(
            ['node', 'mcp_servers/instagram_mcp/server.js', 'post', image_url, caption],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode == 0:
            return json.loads(result.stdout)
        else:
            return {
                'success': False,
                'error': result.stderr
            }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
```

## Image Hosting

Instagram requires **publicly accessible image URLs**. Options:

### Option 1: Imgur (Free, Easy)

```bash
# Upload image to Imgur
curl -X POST \
  -H "Authorization: Client-ID YOUR_IMGUR_CLIENT_ID" \
  -F "image=@/path/to/image.jpg" \
  https://api.imgur.com/3/image
```

### Option 2: AWS S3 (Professional)

1. Upload images to S3 bucket
2. Make bucket/objects public
3. Use S3 URL in Graph API

### Option 3: Your Own Server

1. Host images on your web server
2. Ensure HTTPS enabled
3. Set proper CORS headers

## Workflow Example

### Automated Posting with Images

1. **Draft Creation**: User creates post with image URL
   ```markdown
   ---
   type: instagram_post
   image_url: https://imgur.com/abc123.jpg
   caption: Hello! Check out my new handmade art collection.
   ---
   ```

2. **Approval**: Move to `/Approved` folder

3. **Processing**: Orchestrator detects and posts via Graph API
   ```python
   result = post_with_graph_api(image_url, caption)
   ```

4. **Logging**: Action logged with media ID

5. **Completion**: File moved to `/Done`

## Rate Limits

Instagram Graph API limits:
- **200 requests per hour** per user
- **25 posts per day** per account
- **5 carousel posts per day**

Best practices:
- Space posts 30+ minutes apart
- Don't exceed 10 posts per day
- Monitor rate limit headers

## Troubleshooting

### Error: "Invalid OAuth access token"

**Solution**: Token expired, generate new long-lived token

### Error: "Image could not be downloaded"

**Solutions**:
- Ensure image URL is publicly accessible
- Check image format (JPG, PNG supported)
- Verify HTTPS (not HTTP)
- Image must be < 8MB

### Error: "Permissions error"

**Solution**: Re-grant permissions in Graph API Explorer

### Error: "Instagram account not found"

**Solution**: Verify Instagram Business Account ID is correct

## Security Best Practices

1. **Never commit tokens**: Add `.env` to `.gitignore`
2. **Rotate tokens**: Refresh every 60 days
3. **Use long-lived tokens**: Not short-lived ones
4. **Monitor usage**: Check Developer Dashboard
5. **Secure storage**: Use environment variables

## Advanced Features

### Carousel Posts

Post multiple images in one post:

```javascript
const imageUrls = [
  'https://example.com/art1.jpg',
  'https://example.com/art2.jpg',
  'https://example.com/art3.jpg'
];

await api.postCarousel(imageUrls, 'Check out my latest collection!');
```

### Post Insights

Get analytics for your posts:

```javascript
const insights = await api.getMediaInsights(mediaId);
console.log('Engagement:', insights.engagement);
console.log('Reach:', insights.reach);
```

### Scheduled Posting

Use orchestrator to schedule posts:

```python
# Schedule post for 6 PM daily
schedule.every().day.at("18:00").do(process_approved_posts)
```

## Cost

Instagram Graph API is **FREE** for:
- Basic posting
- Content publishing
- Insights (basic)

No credit card required.

## Comparison: Web Automation vs Graph API

| Feature | Web Automation | Graph API |
|---------|---------------|-----------|
| Official Support | ❌ No | ✅ Yes |
| Text-only Posts | ❌ No | ❌ No |
| Image Posts | ❌ Limited | ✅ Yes |
| Video Posts | ❌ No | ✅ Yes |
| Carousel Posts | ❌ No | ✅ Yes |
| Reliability | ⚠️ Fragile | ✅ Stable |
| Rate Limits | ⚠️ Aggressive | ✅ Generous |
| Account Risk | ⚠️ High | ✅ None |
| Setup Complexity | ✅ Easy | ⚠️ Moderate |

**Recommendation**: Use Graph API for production.

## Next Steps

1. ✅ Create Facebook App
2. ✅ Get access token
3. ✅ Get business account ID
4. ✅ Configure `.env`
5. ✅ Install dependencies
6. ✅ Test connection
7. ✅ Post first image
8. ✅ Integrate with orchestrator

## Resources

- [Instagram Graph API Documentation](https://developers.facebook.com/docs/instagram-api/)
- [Content Publishing Guide](https://developers.facebook.com/docs/instagram-api/guides/content-publishing)
- [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
- [Access Token Debugger](https://developers.facebook.com/tools/debug/accesstoken/)

## Support

For issues:
1. Check [Instagram API Changelog](https://developers.facebook.com/docs/instagram-api/changelog)
2. Review [Common Errors](https://developers.facebook.com/docs/instagram-api/reference/error-codes)
3. Test in Graph API Explorer
4. Check Developer Dashboard for alerts

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
*Instagram Graph API MCP Server v1.0*
