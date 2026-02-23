#!/usr/bin/env python3
"""
Manual Gmail Authentication Helper
For WSL/headless environments where browser cannot auto-open
"""

import os
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
          'https://www.googleapis.com/auth/gmail.modify']

def main():
    credentials_path = 'credentials.json'
    token_path = 'token.json'

    if not os.path.exists(credentials_path):
        print(f"✗ Error: {credentials_path} not found")
        return

    if os.path.exists(token_path):
        print(f"✓ Token already exists at {token_path}")
        print("  Delete it if you want to re-authenticate")
        return

    print("\n" + "="*70)
    print("  GMAIL AUTHENTICATION - MANUAL MODE")
    print("="*70)
    print("\nSince you're in WSL, follow these steps:\n")

    print("1. The authentication URL will be displayed below")
    print("2. Copy the ENTIRE URL")
    print("3. Open it in your Windows browser (Chrome/Edge/Firefox)")
    print("4. Log in to your Gmail account")
    print("5. Grant permissions")
    print("6. You'll be redirected to a localhost URL")
    print("7. Copy the ENTIRE redirect URL from browser address bar")
    print("8. Paste it back here when prompted\n")
    print("="*70 + "\n")

    # Create flow
    flow = InstalledAppFlow.from_client_secrets_file(
        credentials_path,
        SCOPES,
        redirect_uri='urn:ietf:wg:oauth:2.0:oob'  # Manual mode
    )

    # Get authorization URL
    auth_url, _ = flow.authorization_url(prompt='consent')

    print("🔗 STEP 1: Copy this URL and open in your Windows browser:\n")
    print(auth_url)
    print("\n" + "="*70 + "\n")

    # Wait for user to paste the authorization code
    print("📋 STEP 2: After authorizing, you'll see an authorization code.")
    print("           Copy that code and paste it here:\n")

    code = input("Enter authorization code: ").strip()

    if not code:
        print("\n✗ No code entered. Exiting.")
        return

    try:
        # Exchange code for token
        print("\n🔄 Exchanging code for token...")
        flow.fetch_token(code=code)

        # Save credentials
        creds = flow.credentials
        with open(token_path, 'w') as token:
            token.write(creds.to_json())

        print(f"\n✓ Success! Token saved to {token_path}")
        print("✓ You can now run: python3 watcher_gmail.py")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("  Please try again")

if __name__ == "__main__":
    main()
