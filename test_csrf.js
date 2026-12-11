/**
 * Test script to verify CSRF protection implementation
 */

const axios = require('axios');

async function testCSRFProtection() {
  console.log('Testing CSRF Protection Implementation...\n');
  
  const baseURL = 'http://localhost:5000';
  
  try {
    // Test 1: Fetch CSRF token
    console.log('1. Fetching CSRF token...');
    const tokenResponse = await axios.get(`${baseURL}/api/csrf-token`);
    const csrfToken = tokenResponse.data.csrfToken;
    console.log(`   ✓ CSRF Token received: ${csrfToken ? 'Yes' : 'No'}`);
    
    // Test 2: Try a GET request to history endpoint (should work without CSRF)
    console.log('\n2. Testing GET request to /api/history...');
    const historyResponse = await axios.get(`${baseURL}/api/history`);
    console.log(`   ✓ GET request successful: Status ${historyResponse.status}`);
    
    // Test 3: Try POST without CSRF token (should fail)
    console.log('\n3. Testing POST request without CSRF token (should fail)...');
    try {
      const badPostResponse = await axios.post(`${baseURL}/api/check`, {
        username: 'test_user',
        platform: 'instagram'
      });
      console.log('   ⚠ POST request without CSRF token succeeded (unexpected!)');
    } catch (error) {
      if (error.response && (error.response.status === 403 || error.message.includes('EBADCSRFTOKEN'))) {
        console.log('   ✓ POST request without CSRF token failed as expected (CSRF protection active)');
      } else {
        console.log(`   ⚠ POST request failed with unexpected error: ${error.message}`);
      }
    }
    
    // Test 4: Try POST with CSRF token (should succeed)
    console.log('\n4. Testing POST request with CSRF token...');
    try {
      const goodPostResponse = await axios.post(`${baseURL}/api/check`, {
        username: 'test_user',
        platform: 'instagram'
      }, {
        headers: {
          'CSRF-Token': csrfToken,
          'Content-Type': 'application/json'
        }
      });
      console.log(`   ✓ POST request with CSRF token succeeded: Status ${goodPostResponse.status}`);
    } catch (error) {
      console.log(`   ⚠ POST request with CSRF token failed: ${error.message}`);
    }
    
    console.log('\n✅ CSRF Protection test completed!');
    
  } catch (error) {
    console.error(`❌ Test failed with error: ${error.message}`);
    if (error.code === 'ECONNREFUSED') {
      console.error('   Make sure your backend server is running on port 5000');
    }
  }
}

// Run the test
if (require.main === module) {
  testCSRFProtection();
}

module.exports = { testCSRFProtection };