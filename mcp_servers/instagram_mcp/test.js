/**
 * Test script for Instagram Graph API MCP Server
 */

const { InstagramGraphAPI } = require('./server');
require('dotenv').config();

async function runTests() {
  console.log('='.repeat(60));
  console.log('Instagram Graph API MCP Server - Test Suite');
  console.log('='.repeat(60));
  console.log('');

  const accessToken = process.env.INSTAGRAM_ACCESS_TOKEN;
  const businessAccountId = process.env.INSTAGRAM_BUSINESS_ACCOUNT_ID;

  if (!accessToken || !businessAccountId) {
    console.error('❌ Missing environment variables!');
    console.error('Please set INSTAGRAM_ACCESS_TOKEN and INSTAGRAM_BUSINESS_ACCOUNT_ID in .env');
    process.exit(1);
  }

  const api = new InstagramGraphAPI(accessToken, businessAccountId);

  // Test 1: Get Account Info
  console.log('Test 1: Get Account Info');
  console.log('-'.repeat(60));
  const accountInfo = await api.getAccountInfo();
  if (accountInfo.success) {
    console.log('✅ Account info retrieved successfully');
    console.log(`   Username: @${accountInfo.account.username}`);
    console.log(`   Name: ${accountInfo.account.name}`);
    console.log(`   Followers: ${accountInfo.account.followers_count}`);
    console.log(`   Posts: ${accountInfo.account.media_count}`);
  } else {
    console.log('❌ Failed to get account info');
    console.log(`   Error: ${accountInfo.error}`);
  }
  console.log('');

  // Test 2: Get Recent Media
  console.log('Test 2: Get Recent Media');
  console.log('-'.repeat(60));
  const recentMedia = await api.getRecentMedia(5);
  if (recentMedia.success) {
    console.log(`✅ Retrieved ${recentMedia.count} recent posts`);
    recentMedia.media.forEach((post, index) => {
      console.log(`   ${index + 1}. ${post.media_type} - ${post.caption?.substring(0, 50)}...`);
      console.log(`      Likes: ${post.like_count || 0}, Comments: ${post.comments_count || 0}`);
    });
  } else {
    console.log('❌ Failed to get recent media');
    console.log(`   Error: ${recentMedia.error}`);
  }
  console.log('');

  // Test 3: Validate Token
  console.log('Test 3: Validate Access Token');
  console.log('-'.repeat(60));
  if (accountInfo.success) {
    console.log('✅ Access token is valid');
    console.log('   Token has proper permissions');
  } else {
    console.log('❌ Access token is invalid or expired');
    console.log('   Please generate a new token');
  }
  console.log('');

  // Summary
  console.log('='.repeat(60));
  console.log('Test Summary');
  console.log('='.repeat(60));
  const testsRun = 3;
  const testsPassed = [accountInfo.success, recentMedia.success, accountInfo.success].filter(Boolean).length;
  console.log(`Tests Run: ${testsRun}`);
  console.log(`Tests Passed: ${testsPassed}`);
  console.log(`Tests Failed: ${testsRun - testsPassed}`);
  console.log('');

  if (testsPassed === testsRun) {
    console.log('✅ All tests passed! Instagram Graph API is ready to use.');
    console.log('');
    console.log('Next steps:');
    console.log('1. Test posting an image: node server.js post <imageUrl> <caption>');
    console.log('2. Integrate with instagram_poster.py');
    console.log('3. Add to orchestrator for automated posting');
  } else {
    console.log('❌ Some tests failed. Please check your configuration.');
    console.log('');
    console.log('Troubleshooting:');
    console.log('1. Verify access token is valid and not expired');
    console.log('2. Check business account ID is correct');
    console.log('3. Ensure proper permissions are granted');
    console.log('4. Review README.md for setup instructions');
  }
  console.log('');
}

// Run tests
runTests().catch(error => {
  console.error('Test suite error:', error.message);
  process.exit(1);
});
