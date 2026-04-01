/**
 * Instagram Graph API MCP Server
 * Provides Instagram posting capabilities via official Graph API
 * Part of Personal AI Employee Hackathon 0 - Gold Tier
 */

const axios = require('axios');
const FormData = require('form-data');
require('dotenv').config();

const GRAPH_API_VERSION = 'v19.0';
const GRAPH_API_BASE = `https://graph.facebook.com/${GRAPH_API_VERSION}`;

class InstagramGraphAPI {
  constructor(accessToken, businessAccountId) {
    this.accessToken = accessToken;
    this.businessAccountId = businessAccountId;
  }

  /**
   * Post a single image to Instagram
   * @param {string} imageUrl - Publicly accessible image URL
   * @param {string} caption - Post caption (optional)
   * @returns {Promise<object>} - Post result with media ID
   */
  async postImage(imageUrl, caption = '') {
    try {
      // Step 1: Create media container
      console.error('Creating media container...'); // Use stderr for logs
      const containerResponse = await axios.post(
        `${GRAPH_API_BASE}/${this.businessAccountId}/media`,
        {
          image_url: imageUrl,
          caption: caption,
          access_token: this.accessToken
        }
      );

      const creationId = containerResponse.data.id;
      console.error(`Media container created: ${creationId}`);

      // Step 2: Publish media
      console.error('Publishing media...');
      const publishResponse = await axios.post(
        `${GRAPH_API_BASE}/${this.businessAccountId}/media_publish`,
        {
          creation_id: creationId,
          access_token: this.accessToken
        }
      );

      console.error(`Post published: ${publishResponse.data.id}`);
      return {
        success: true,
        mediaId: publishResponse.data.id,
        containerId: creationId
      };
    } catch (error) {
      console.error('Error posting image:', error.response?.data || error.message);
      return {
        success: false,
        error: error.response?.data?.error?.message || error.message
      };
    }
  }

  /**
   * Post a carousel (multiple images) to Instagram
   * @param {Array<string>} imageUrls - Array of publicly accessible image URLs
   * @param {string} caption - Post caption (optional)
   * @returns {Promise<object>} - Post result with media ID
   */
  async postCarousel(imageUrls, caption = '') {
    try {
      // Step 1: Create media containers for each image
      console.error(`Creating ${imageUrls.length} media containers...`);
      const containerIds = [];

      for (const imageUrl of imageUrls) {
        const response = await axios.post(
          `${GRAPH_API_BASE}/${this.businessAccountId}/media`,
          {
            image_url: imageUrl,
            is_carousel_item: true,
            access_token: this.accessToken
          }
        );
        containerIds.push(response.data.id);
        console.error(`Container created: ${response.data.id}`);
      }

      // Step 2: Create carousel container
      console.error('Creating carousel container...');
      const carouselResponse = await axios.post(
        `${GRAPH_API_BASE}/${this.businessAccountId}/media`,
        {
          media_type: 'CAROUSEL',
          children: containerIds.join(','),
          caption: caption,
          access_token: this.accessToken
        }
      );

      const carouselId = carouselResponse.data.id;
      console.error(`Carousel container created: ${carouselId}`);

      // Step 3: Publish carousel
      console.error('Publishing carousel...');
      const publishResponse = await axios.post(
        `${GRAPH_API_BASE}/${this.businessAccountId}/media_publish`,
        {
          creation_id: carouselId,
          access_token: this.accessToken
        }
      );

      console.error(`Carousel published: ${publishResponse.data.id}`);
      return {
        success: true,
        mediaId: publishResponse.data.id,
        containerId: carouselId,
        itemCount: imageUrls.length
      };
    } catch (error) {
      console.error('Error posting carousel:', error.response?.data || error.message);
      return {
        success: false,
        error: error.response?.data?.error?.message || error.message
      };
    }
  }

  /**
   * Get Instagram account info
   * @returns {Promise<object>} - Account information
   */
  async getAccountInfo() {
    try {
      const response = await axios.get(
        `${GRAPH_API_BASE}/${this.businessAccountId}`,
        {
          params: {
            fields: 'id,username,name,profile_picture_url,followers_count,follows_count,media_count',
            access_token: this.accessToken
          }
        }
      );

      return {
        success: true,
        account: response.data
      };
    } catch (error) {
      console.error('Error getting account info:', error.response?.data || error.message);
      return {
        success: false,
        error: error.response?.data?.error?.message || error.message
      };
    }
  }

  /**
   * Get recent media posts
   * @param {number} limit - Number of posts to retrieve (default: 10)
   * @returns {Promise<object>} - Recent media posts
   */
  async getRecentMedia(limit = 10) {
    try {
      const response = await axios.get(
        `${GRAPH_API_BASE}/${this.businessAccountId}/media`,
        {
          params: {
            fields: 'id,caption,media_type,media_url,permalink,timestamp,like_count,comments_count',
            limit: limit,
            access_token: this.accessToken
          }
        }
      );

      return {
        success: true,
        media: response.data.data,
        count: response.data.data.length
      };
    } catch (error) {
      console.error('Error getting recent media:', error.response?.data || error.message);
      return {
        success: false,
        error: error.response?.data?.error?.message || error.message
      };
    }
  }

  /**
   * Get insights for a media post
   * @param {string} mediaId - Instagram media ID
   * @returns {Promise<object>} - Media insights
   */
  async getMediaInsights(mediaId) {
    try {
      const response = await axios.get(
        `${GRAPH_API_BASE}/${mediaId}/insights`,
        {
          params: {
            metric: 'engagement,impressions,reach,saved',
            access_token: this.accessToken
          }
        }
      );

      return {
        success: true,
        insights: response.data.data
      };
    } catch (error) {
      console.error('Error getting media insights:', error.response?.data || error.message);
      return {
        success: false,
        error: error.response?.data?.error?.message || error.message
      };
    }
  }
}

// MCP Server Interface
class InstagramMCPServer {
  constructor() {
    this.accessToken = process.env.INSTAGRAM_ACCESS_TOKEN;
    this.businessAccountId = process.env.INSTAGRAM_BUSINESS_ACCOUNT_ID;

    if (!this.accessToken || !this.businessAccountId) {
      throw new Error('Missing required environment variables: INSTAGRAM_ACCESS_TOKEN, INSTAGRAM_BUSINESS_ACCOUNT_ID');
    }

    this.api = new InstagramGraphAPI(this.accessToken, this.businessAccountId);
  }

  async handleRequest(action, params) {
    switch (action) {
      case 'post_image':
        return await this.api.postImage(params.imageUrl, params.caption);

      case 'post_carousel':
        return await this.api.postCarousel(params.imageUrls, params.caption);

      case 'get_account_info':
        return await this.api.getAccountInfo();

      case 'get_recent_media':
        return await this.api.getRecentMedia(params.limit);

      case 'get_media_insights':
        return await this.api.getMediaInsights(params.mediaId);

      default:
        return {
          success: false,
          error: `Unknown action: ${action}`
        };
    }
  }
}

// Export for use as module
module.exports = { InstagramGraphAPI, InstagramMCPServer };

// CLI interface for testing
if (require.main === module) {
  const args = process.argv.slice(2);
  const action = args[0];

  if (!action) {
    console.log('Usage: node server.js <action> [params]');
    console.log('Actions:');
    console.log('  test - Test connection and get account info');
    console.log('  post <imageUrl> <caption> - Post single image');
    console.log('  carousel <imageUrl1,imageUrl2,...> <caption> - Post carousel');
    console.log('  recent [limit] - Get recent media posts');
    process.exit(1);
  }

  const server = new InstagramMCPServer();

  (async () => {
    try {
      let result;

      switch (action) {
        case 'test':
          result = await server.handleRequest('get_account_info', {});
          console.log(JSON.stringify(result, null, 2));
          break;

        case 'post':
          if (args.length < 3) {
            console.error('Usage: node server.js post <imageUrl> <caption>');
            process.exit(1);
          }
          result = await server.handleRequest('post_image', {
            imageUrl: args[1],
            caption: args[2]
          });
          console.log(JSON.stringify(result, null, 2));
          break;

        case 'carousel':
          if (args.length < 3) {
            console.error('Usage: node server.js carousel <imageUrl1,imageUrl2,...> <caption>');
            process.exit(1);
          }
          result = await server.handleRequest('post_carousel', {
            imageUrls: args[1].split(','),
            caption: args[2]
          });
          console.log(JSON.stringify(result, null, 2));
          break;

        case 'recent':
          const limit = args[1] ? parseInt(args[1]) : 10;
          result = await server.handleRequest('get_recent_media', { limit });
          console.log(JSON.stringify(result, null, 2));
          break;

        default:
          console.error(`Unknown action: ${action}`);
          process.exit(1);
      }
    } catch (error) {
      console.error('Error:', error.message);
      process.exit(1);
    }
  })();
}
