#!/usr/bin/env python3
"""
Visa Bulletin Monitor - Manual Trigger Script
Cross-platform Python version
"""

import subprocess
import json
import sys
import requests

def get_api_endpoint():
    """Get API endpoint from Terraform output"""
    try:
        result = subprocess.run(
            ['terraform', 'output', '-raw', 'api_endpoint'],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        print("❌ Error: Could not get API endpoint from Terraform")
        print("   Make sure you've run 'terraform apply' first")
        sys.exit(1)

def trigger_lambda(api_endpoint):
    """Trigger Lambda via API Gateway"""
    try:
        print(f"🔗 API Endpoint: {api_endpoint}")
        print()
        print("Triggering Lambda function...")
        print()
        
        response = requests.get(api_endpoint, timeout=30)
        
        print(f"HTTP Status: {response.status_code}")
        print()
        
        if response.status_code == 200:
            print("✅ Success! Lambda triggered.")
            print()
            print("Response:")
            try:
                print(json.dumps(response.json(), indent=2))
            except:
                print(response.text)
            print()
            print("📧 Check your email for notification!")
            print("📊 View logs: aws logs tail /aws/lambda/Visa-Bulletin-Monitor --since 5m")
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            print()
            print("Response:")
            print(response.text)
            sys.exit(1)
            
    except requests.RequestException as e:
        print(f"❌ Error calling API: {e}")
        sys.exit(1)

def main():
    print("=" * 50)
    print("Visa Bulletin Monitor - Manual Trigger")
    print("=" * 50)
    print()
    
    api_endpoint = get_api_endpoint()
    trigger_lambda(api_endpoint)
    
    print()
    print("=" * 50)

if __name__ == "__main__":
    main()
