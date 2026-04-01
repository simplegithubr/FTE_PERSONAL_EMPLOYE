const axios = require('axios');

async function testOdoo() {
    try {
        // Test connection
        const response = await axios.post('http://localhost:8069/jsonrpc', {
            jsonrpc: '2.0',
            method: 'call',
            params: {
                service: 'common',
                method: 'version'
            },
            id: 1
        });
        
        console.log('✓ Odoo is accessible');
        console.log('Version info:', JSON.stringify(response.data.result, null, 2));
        
        // Test authentication (will fail without database, but shows API works)
        const authResponse = await axios.post('http://localhost:8069/jsonrpc', {
            jsonrpc: '2.0',
            method: 'call',
            params: {
                service: 'common',
                method: 'authenticate',
                args: ['ai_employee_db', 'admin', 'admin', {}]
            },
            id: 2
        });
        
        if (authResponse.data.result) {
            console.log('✓ Database exists and authentication works');
            console.log('User ID:', authResponse.data.result);
        } else {
            console.log('ℹ Database not yet created (this is normal for first setup)');
        }
        
    } catch (error) {
        if (error.response) {
            console.log('API Response:', error.response.data);
        } else {
            console.log('Error:', error.message);
        }
    }
}

testOdoo();
