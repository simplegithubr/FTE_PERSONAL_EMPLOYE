# Instagram Graph API - Quick Start

Get Instagram posting with images working in 15 minutes.

## What You Need

1. Instagram Business Account (convert in app settings)
2. Facebook Page (connect to Instagram)
3. Facebook Developer Account (free at developers.facebook.com)

## 5-Minute Setup

### Step 1: Get Access Token (5 min)

1. Go to [developers.facebook.com](https://developers.facebook.com)
2. Create App → Business type
3. Add Product → Instagram Graph API
4. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
5. Select your app
6. Click "Generate Access Token"
7. Grant permissions:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_read_engagement`
8. Copy the token

### Step 2: Get Business Account ID (2 min)

In Graph API Explorer:

1. Request: `GET /me/accounts`
2. Copy your Page ID
3. Request: `GET /{PAGE_ID}?fields=instagram_business_account`
4. Copy the `instagram_business_account.id`

### Step 3: Configure (1 min)

Create `mcp_servers/instagram_mcp/.env`:

```env
INSTAGRAM_ACCESS_TOKEN=paste_your_token_here
INSTAGRAM_BUSINESS_ACCOUNT_ID=paste_your_id_here
```

### Step 4: Test (1 min)

```bash
cd mcp_servers/instagram_mcp
node test.js
```

Expected output:
```
✅ All tests passed! Instagram Graph API is ready to use.
```

### Step 5: Post Your First Image (1 min)

```bash
node server.js post "https://i.imgur.com/example.jpg" "Hello from Instagram Graph API!"
```

## Usage

### Post Single Image

```bash
node server.js post "IMAGE_URL" "Caption text"
```

### Post Multiple Images (Carousel)

```bash
node server.js carousel "URL1,URL2,URL3" "Caption text"
```

### Get Recent Posts

```bash
node server.js recent 10
```

## Image Hosting

Instagram requires publicly accessible URLs. Quick options:

**Imgur (Easiest)**:
1. Go to imgur.com
2. Upload image
3. Right-click → Copy image address
4. Use that URL

**Your Server**:
- Host images on your website
- Must be HTTPS
- Must be publicly accessible

## Integration with Your System

The Python poster will automatically use Graph API when configured:

```python
# In instagram_poster.py
result = post_with_graph_api(image_url, caption)
```

## Troubleshooting

**"Invalid OAuth access token"**
→ Token expired (lasts 1-2 hours). Generate new one or use long-lived token.

**"Image could not be downloaded"**
→ Image URL must be publicly accessible HTTPS URL.

**"Permissions error"**
→ Re-grant permissions in Graph API Explorer.

## Long-Lived Token (60 days)

For production, exchange for long-lived token:

```bash
curl "https://graph.facebook.com/v19.0/oauth/access_token?grant_type=fb_exchange_token&client_id=YOUR_APP_ID&client_secret=YOUR_APP_SECRET&fb_exchange_token=SHORT_TOKEN"
```

Save the returned `access_token` in `.env`.

## Next Steps

1. ✅ Test connection: `node test.js`
2. ✅ Post test image: `node server.js post ...`
3. ✅ Integrate with Python poster
4. ✅ Add to orchestrator
5. ✅ Post to Kinzas Bazar!

---

**Need Help?** See full guide: `README.md`
