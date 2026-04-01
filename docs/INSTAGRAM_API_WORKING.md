# Instagram Graph API - WORKING SETUP ✅

## Status: FULLY OPERATIONAL

**Test Post Published:** https://www.instagram.com/p/DV87T3oDQXe/
**Date:** March 16, 2026, 9:26 PM
**Account:** @sagarsheikh5142026

---

## Working Configuration

### Credentials (in `.env` and `mcp_servers/instagram_mcp/.env`)

```env
INSTAGRAM_ACCESS_TOKEN=EAAc3YQx8XnMBQZBqVaZBdbRU6AlTghqO6RVbJbsDkDQZCDn3mz3SZAe7xbX2XJ4bCyiwS97Q2Jl1wVsGxbBipI6H0FdUwZCy2cNeA2krGKxyqJf3vQynVQgyrkU2O9gf6cF4hW1UFMHZBzn93tPE6hZBV4TpCCt6ZAzPyC8iboZBArVI6pUMWy5ZA4QWR7DtnCzbqLxSUXt9zZCTl4wjWRQ3D3IOX63NBIcXt8TTZC7othwZD
INSTAGRAM_BUSINESS_ACCOUNT_ID=17841480702123174
FACEBOOK_PAGE_ID=1034464899752623
```

### Account Details

- **Facebook Page:** Kinzaa's Bazar (ID: 1034464899752623)
- **Instagram Business Account:** @sagarsheikh5142026 (ID: 17841480702123174)
- **Token Type:** Page Access Token
- **Token Expires:** March 16, 2026, 10:00 PM

### Granted Permissions ✅

- `pages_show_list`
- `pages_messaging`
- `instagram_basic`
- `instagram_content_publish` ✅ (Key permission for posting)
- `instagram_manage_messages`
- `pages_read_engagement`
- `pages_manage_posts`
- `whatsapp_business_messaging`

---

## Key Learnings

### What Works ✅

1. **Reliable Image Sources:**
   - Wikipedia images: `https://upload.wikimedia.org/...`
   - Direct CDN URLs with proper HTTPS
   - Images with correct aspect ratios

2. **Image Requirements:**
   - Must be publicly accessible (HTTPS)
   - Supported formats: JPG, PNG
   - Aspect ratios: 1:1 (square), 4:5 (portrait), 1.91:1 (landscape)
   - Min resolution: 320px
   - Max file size: 8MB

### What Doesn't Work ❌

1. **Problematic Image Sources:**
   - `picsum.photos` - Returns error 9004
   - `via.placeholder.com` - Returns error 9004
   - Some dynamic image generators
   - Images with unsupported aspect ratios

2. **Common Errors:**
   - Error 9004: "Only photo or video can be accepted" - Usually bad image URL or format
   - Error 36003: "Aspect ratio not supported" - Image dimensions don't meet Instagram requirements

---

## How to Post (Working Method)

### Method 1: Using Node.js Directly

```bash
cd mcp_servers/instagram_mcp

node -e "
const axios = require('axios');
require('dotenv').config();

const token = process.env.INSTAGRAM_ACCESS_TOKEN;
const igId = process.env.INSTAGRAM_BUSINESS_ACCOUNT_ID;

const imageUrl = 'YOUR_IMAGE_URL_HERE';
const caption = 'Your caption here';

axios.post(\`https://graph.facebook.com/v19.0/\${igId}/media\`, null, {
  params: { image_url: imageUrl, caption: caption, access_token: token }
})
.then(res => {
  const containerId = res.data.id;
  console.log('Container created:', containerId);

  setTimeout(() => {
    axios.post(\`https://graph.facebook.com/v19.0/\${igId}/media_publish\`, null, {
      params: { creation_id: containerId, access_token: token }
    })
    .then(res => console.log('Published! Media ID:', res.data.id))
    .catch(err => console.log('Error:', err.response?.data?.error?.message));
  }, 5000);
})
.catch(err => console.log('Error:', err.response?.data?.error?.message));
"
```

### Method 2: Using Python (instagram_graph_api.py)

```python
from instagram_graph_api import InstagramGraphAPI

api = InstagramGraphAPI()
result = api.post_image(
    image_url='YOUR_IMAGE_URL_HERE',
    caption='Your caption here'
)
print(f"Posted! Media ID: {result['id']}")
```

---

## Next Steps for Kinzaa's Bazar

### Immediate (Today)

1. ✅ Instagram Graph API working
2. ✅ Test post published successfully
3. ⏳ Upload product images to reliable hosting (Imgur, Cloudinary, or your own server)

### Short Term (This Week)

1. **Image Hosting Setup:**
   - Create Imgur account for product photos
   - Or use Cloudinary (better for business)
   - Upload all handmade art photos

2. **Test Real Product Post:**
   - Upload a Kinzaa's Bazar product image
   - Post via Graph API
   - Verify it appears correctly

3. **Integrate with Watcher:**
   - Update `instagram_poster.py` to use Graph API
   - Test automated posting workflow

### Long Term (Next Week)

1. **Automated Posting:**
   - Schedule posts via `/Pending_Approval` workflow
   - Human approval before posting
   - Automatic posting after approval

2. **Token Refresh:**
   - Current token expires March 16, 2026, 10:00 PM
   - Set up token refresh mechanism
   - Or generate long-lived token (60 days)

---

## Troubleshooting

### If Posting Fails

1. **Check image URL:**
   ```bash
   curl -I YOUR_IMAGE_URL
   ```
   Should return `200 OK` and `Content-Type: image/jpeg` or `image/png`

2. **Verify token:**
   ```bash
   cd mcp_servers/instagram_mcp
   node diagnose.js
   ```

3. **Check image dimensions:**
   - Use online tool to verify aspect ratio
   - Ensure minimum 320px width

### If Token Expires

1. Go to Graph API Explorer: https://developers.facebook.com/tools/explorer/
2. Select your app (ID: 2031214797807219)
3. Generate new User Access Token with permissions
4. Get Page Access Token: `GET /me/accounts`
5. Update `.env` files

---

## Success Metrics

- ✅ Instagram Business Account connected
- ✅ Page Access Token with correct permissions
- ✅ Test post published successfully
- ✅ Post visible on Instagram
- ✅ API returning proper media IDs

**Status: READY FOR PRODUCTION USE** 🚀

---

## Support

- Instagram Graph API Docs: https://developers.facebook.com/docs/instagram-api
- Graph API Explorer: https://developers.facebook.com/tools/explorer/
- Test Post: https://www.instagram.com/p/DV87T3oDQXe/
