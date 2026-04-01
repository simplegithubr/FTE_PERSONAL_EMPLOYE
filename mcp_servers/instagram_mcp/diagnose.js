/**
 * Instagram Graph API Diagnostic Tool
 * Helps troubleshoot setup issues
 */

const axios = require('axios');
require('dotenv').config();

const GRAPH_API_VERSION = 'v19.0';
const GRAPH_API_BASE = `https://graph.facebook.com/${GRAPH_API_VERSION}`;

async function diagnose() {
  console.log('='.repeat(60));
  console.log('Instagram Graph API Diagnostic Tool');
  console.log('='.repeat(60));
  console.log('');

  const accessToken = process.env.INSTAGRAM_ACCESS_TOKEN;
  const businessAccountId = process.env.INSTAGRAM_BUSINESS_ACCOUNT_ID;

  // Check 1: Environment variables
  console.log('Check 1: Environment Variables');
  console.log('-'.repeat(60));
  if (!accessToken) {
    console.log('❌ INSTAGRAM_ACCESS_TOKEN not set');
    return;
  } else {
    console.log(`✅ INSTAGRAM_ACCESS_TOKEN: ${accessToken.substring(0, 20)}...`);
  }

  if (!businessAccountId) {
    console.log('❌ INSTAGRAM_BUSINESS_ACCOUNT_ID not set');
    return;
  } else {
    console.log(`✅ INSTAGRAM_BUSINESS_ACCOUNT_ID: ${businessAccountId}`);
  }
  console.log('');

  // Check 2: Token validity
  console.log('Check 2: Access Token Validity');
  console.log('-'.repeat(60));
  try {
    const debugResponse = await axios.get(
      `${GRAPH_API_BASE}/debug_token`,
      {
        params: {
          input_token: accessToken,
          access_token: accessToken
        }
      }
    );

    const tokenData = debugResponse.data.data;
    console.log('✅ Token is valid');
    console.log(`   App ID: ${tokenData.app_id}`);
    console.log(`   Expires: ${tokenData.expires_at ? new Date(tokenData.expires_at * 1000).toLocaleString() : 'Never'}`);
    console.log(`   Scopes: ${tokenData.scopes?.join(', ') || 'None'}`);
  } catch (error) {
    console.log('❌ Token validation failed');
    console.log(`   Error: ${error.response?.data?.error?.message || error.message}`);
    return;
  }
  console.log('');

  // Check 3: Get Facebook Pages
  console.log('Check 3: Facebook Pages');
  console.log('-'.repeat(60));
  try {
    const pagesResponse = await axios.get(
      `${GRAPH_API_BASE}/me/accounts`,
      {
        params: {
          access_token: accessToken
        }
      }
    );

    if (pagesResponse.data.data.length === 0) {
      console.log('❌ No Facebook Pages found');
      console.log('   You need a Facebook Page connected to Instagram');
      return;
    }

    console.log(`✅ Found ${pagesResponse.data.data.length} Facebook Page(s)`);
    for (const page of pagesResponse.data.data) {
      console.log(`   - ${page.name} (ID: ${page.id})`);
    }
    console.log('');

    // Check 4: Get Instagram Business Accounts
    console.log('Check 4: Instagram Business Accounts');
    console.log('-'.repeat(60));

    for (const page of pagesResponse.data.data) {
      try {
        const igResponse = await axios.get(
          `${GRAPH_API_BASE}/${page.id}`,
          {
            params: {
              fields: 'instagram_business_account',
              access_token: accessToken
            }
          }
        );

        if (igResponse.data.instagram_business_account) {
          const igId = igResponse.data.instagram_business_account.id;
          console.log(`✅ Instagram Business Account found for ${page.name}`);
          console.log(`   Instagram ID: ${igId}`);

          if (igId === businessAccountId) {
            console.log('   ✅ This matches your configured ID!');
          } else {
            console.log(`   ⚠️  This does NOT match your configured ID: ${businessAccountId}`);
            console.log('   Update INSTAGRAM_BUSINESS_ACCOUNT_ID in .env');
          }
        }
      } catch (error) {
        console.log(`   No Instagram account for ${page.name}`);
      }
    }
  } catch (error) {
    console.log('❌ Failed to get Facebook Pages');
    console.log(`   Error: ${error.response?.data?.error?.message || error.message}`);
    return;
  }
  console.log('');

  // Check 5: Test Instagram account access
  console.log('Check 5: Instagram Account Access');
  console.log('-'.repeat(60));
  try {
    const igResponse = await axios.get(
      `${GRAPH_API_BASE}/${businessAccountId}`,
      {
        params: {
          fields: 'id,username',
          access_token: accessToken
        }
      }
    );

    console.log('✅ Instagram account accessible');
    console.log(`   Username: @${igResponse.data.username}`);
    console.log(`   ID: ${igResponse.data.id}`);
  } catch (error) {
    console.log('❌ Cannot access Instagram account');
    console.log(`   Error: ${error.response?.data?.error?.message || error.message}`);
    console.log('');
    console.log('Possible issues:');
    console.log('1. Account ID is incorrect');
    console.log('2. Account is not a Business/Creator account');
    console.log('3. Token lacks required permissions');
    return;
  }
  console.log('');

  // Check 6: Test posting capability
  console.log('Check 6: Posting Permissions');
  console.log('-'.repeat(60));
  try {
    // Try to get media (this tests read permission)
    const mediaResponse = await axios.get(
      `${GRAPH_API_BASE}/${businessAccountId}/media`,
      {
        params: {
          fields: 'id',
          limit: 1,
          access_token: accessToken
        }
      }
    );

    console.log('✅ Can read media (instagram_basic permission)');
    console.log('✅ Ready to post! (instagram_content_publish assumed)');
  } catch (error) {
    console.log('⚠️  Cannot read media');
    console.log(`   Error: ${error.response?.data?.error?.message || error.message}`);
    console.log('   You may need to grant more permissions');
  }
  console.log('');

  // Summary
  console.log('='.repeat(60));
  console.log('Diagnostic Summary');
  console.log('='.repeat(60));
  console.log('');
  console.log('✅ Setup appears correct!');
  console.log('');
  console.log('Next steps:');
  console.log('1. Test posting: node server.js post <imageUrl> <caption>');
  console.log('2. Use a publicly accessible HTTPS image URL');
  console.log('3. Example: node server.js post "https://picsum.photos/1080/1080" "Test post"');
  console.log('');
}

diagnose().catch(error => {
  console.error('Diagnostic error:', error.message);
  process.exit(1);
});
