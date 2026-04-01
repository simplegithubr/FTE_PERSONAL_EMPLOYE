import axios from 'axios';

async function testOdoo() {
    console.log('Testing Odoo JSON-RPC API...\n');
    
    try {
        // Test 1: Version info
        const versionResponse = await axios.post('http://localhost:8069/jsonrpc', {
            jsonrpc: '2.0',
            method: 'call',
            params: {
                service: 'common',
                method: 'version'
            },
            id: 1
        });
        
        console.log('✓ Odoo API is accessible');
        console.log('  Server version:', versionResponse.data.result.server_version);
        console.log('  Protocol version:', versionResponse.data.result.protocol_version);
        
        // Test 2: Database list
        const dbResponse = await axios.post('http://localhost:8069/jsonrpc', {
            jsonrpc: '2.0',
            method: 'call',
            params: {
                service: 'db',
                method: 'list'
            },
            id: 2
        });
        
        console.log('\n✓ Database service accessible');
        if (dbResponse.data.result && dbResponse.data.result.length > 0) {
            console.log('  Databases found:', dbResponse.data.result.join(', '));
        } else {
            console.log('  No databases created yet (normal for first setup)');
        }
        
        console.log('\n✓ All API tests passed!');
        console.log('\nNext step: Open http://localhost:8069 to create database');
        
    } catch (error) {
        console.error('✗ Error:', error.message);
        if (error.response) {
            console.error('  Response:', error.response.data);
        }
    }
}

testOdoo();
