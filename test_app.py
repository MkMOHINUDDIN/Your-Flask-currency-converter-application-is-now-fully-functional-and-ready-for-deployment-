#!/usr/bin/env python3
"""
Simple test script to verify the Flask app works correctly
"""

import requests
import json
import time

def test_health_endpoint():
    """Test the health check endpoint"""
    try:
        response = requests.get('http://localhost:5000/health')
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure the app is running on localhost:5000")
        return False

def test_conversion_endpoint():
    """Test the currency conversion endpoint"""
    try:
        data = {
            "from_currency": "INR",
            "to_currency": "USD",
            "amount": 100
        }
        
        response = requests.post(
            'http://localhost:5000/convert',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(data)
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ Currency conversion test passed")
                print(f"   {result['amount']} {result['from_currency']} = {result['converted_amount']} {result['to_currency']}")
                return True
            else:
                print(f"❌ Conversion failed: {result.get('error')}")
                return False
        else:
            print(f"❌ Conversion request failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Conversion test error: {e}")
        return False

def test_history_endpoint():
    """Test the conversion history endpoint"""
    try:
        response = requests.get('http://localhost:5000/history')
        if response.status_code == 200:
            history = response.json()
            print("✅ History endpoint test passed")
            print(f"   Found {len(history)} conversion records")
            return True
        else:
            print(f"❌ History request failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ History test error: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Currency Converter Flask App")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health_endpoint),
        ("Currency Conversion", test_conversion_endpoint),
        ("Conversion History", test_history_endpoint)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name} test...")
        if test_func():
            passed += 1
        time.sleep(1)  # Small delay between tests
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your app is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the errors above.")

if __name__ == "__main__":
    main()
