import requests
import sys


STAGING_URL = "https://5ynt2pkdth.execute-api.us-west-2.amazonaws.com/staging/processCard-staging"

print("Starting Staging API Tests...")
tests_passed = True

# TEST 1Good Payload
print("Test 1: Valid Request...")
good_payload = {
    "bank": "Jeffs Bank",
    "merchant_name": "Contact Climbing",
    "merchant_token": "BqzXGsPJ",
    "customer_name": "Jeff Test", 
    "cc_num": "4111111111111111", 
    "cvv": "456",
    "exp_date": "09/27",
    "amount": "10.00"
}
try:
    res = requests.post(STAGING_URL, json=good_payload, timeout=15)
    if res.status_code == 500 or "Error" in res.text:
        print(f"Failed: API threw an error. Response: {res.text}")
        tests_passed = False
    else:
        print("Passed: API handled valid request.")
except Exception as e:
    print(f"Failed to connect: {e}")
    tests_passed = False

# TEST 2: Missing Data Payload
print("Test 2: Missing card number...")
bad_payload = {
    "bank": "Jeffs Bank",
    "merchant_name": "Contact Climbing",
    "merchant_token": "BqzXGsPJ",
    "amount": "10.00"
}
try:
    res = requests.post(STAGING_URL, json=bad_payload, timeout=15)
    # We EXPECT a rejection message here, not a crash!
    if "Invalid" in res.text or "bad or missing" in res.text or "Not Authorized" in res.text:
        print("Passed: API correctly caught missing info.")
    else:
        print(f"Failed: API did not catch missing card info. Response: {res.text}")
        tests_passed = False
except Exception as e:
    print(f"Failed to connect: {e}")
    tests_passed = False

# Final evaluation
if tests_passed:
    print("\n ALL TESTS PASSED! Ready for Production.")
    sys.exit(0) # Tells GitHub Actions: SUCCESS
else:
    print("\n TESTS FAILED! Stopping pipeline. Do not deploy to production.")
    sys.exit(1) # Tells GitHub Actions: FAILURE