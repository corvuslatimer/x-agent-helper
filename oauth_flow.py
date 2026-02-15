#!/usr/bin/env python3
"""
OAuth 1.0a authentication flow for X API

This script guides you through the one-time setup process:
1. Opens X authorization page in your browser
2. You log in and approve the app
3. Saves credentials to ~/.config/x-agent/credentials.json

Run this once, then use post_tweet.py and search_tweets.py freely.
"""

import tweepy
import json
import webbrowser
from pathlib import Path

# SETUP INSTRUCTIONS:
# 1. Go to https://developer.x.com/en/portal/dashboard
# 2. Create a new app (or use existing)
# 3. Get your API Key (Consumer Key) and API Secret (Consumer Secret)
# 4. Update the values below:

CONSUMER_KEY = "YOUR_CONSUMER_KEY_HERE"
CONSUMER_SECRET = "YOUR_CONSUMER_SECRET_HERE"

def run_oauth_flow():
    """Run the OAuth 1.0a flow to get access tokens"""
    
    if CONSUMER_KEY == "YOUR_CONSUMER_KEY_HERE":
        print("❌ Please update CONSUMER_KEY and CONSUMER_SECRET in this script first!")
        print("\nGet your credentials from: https://developer.x.com/en/portal/dashboard")
        return
    
    print("🐦 Starting X (Twitter) OAuth flow...\n")
    
    try:
        # Create OAuth handler
        auth = tweepy.OAuth1UserHandler(
            CONSUMER_KEY,
            CONSUMER_SECRET,
            callback="oob"  # Out-of-band (manual PIN entry)
        )
        
        # Get authorization URL
        try:
            redirect_url = auth.get_authorization_url()
        except tweepy.TweepyException:
            print("❌ Error getting authorization URL. Check your consumer key and secret.")
            return
        
        print(f"Opening browser to:\n{redirect_url}\n")
        print("If the browser doesn't open, copy the URL above and paste it in your browser.")
        
        # Open in browser
        webbrowser.open(redirect_url)
        
        # Wait for PIN
        print("\nAfter you log in and approve the app, X will show you a PIN code.")
        verifier = input("Enter the PIN: ").strip()
        
        # Get access tokens
        try:
            access_token, access_token_secret = auth.get_access_token(verifier)
        except tweepy.TweepyException:
            print("❌ Error getting access token. Check the PIN and try again.")
            return
        
        # Test the credentials
        client = tweepy.Client(
            consumer_key=CONSUMER_KEY,
            consumer_secret=CONSUMER_SECRET,
            access_token=access_token,
            access_token_secret=access_token_secret
        )
        
        me = client.get_me()
        username = me.data.username
        
        print(f"\n✅ Successfully authenticated as @{username}!")
        
        # Save credentials
        config_dir = Path.home() / '.config' / 'x-agent'
        config_dir.mkdir(parents=True, exist_ok=True)
        
        config_path = config_dir / 'credentials.json'
        
        credentials = {
            "consumer_key": CONSUMER_KEY,
            "consumer_secret": CONSUMER_SECRET,
            "access_token": access_token,
            "access_token_secret": access_token_secret,
            "username": username
        }
        
        with open(config_path, 'w') as f:
            json.dump(credentials, f, indent=2)
        
        # Set restrictive permissions
        config_path.chmod(0o600)
        
        print(f"\n✅ Credentials saved to: {config_path}")
        print("\nYou're all set! Try:")
        print('  python3 post_tweet.py "Hello from an AI agent! 🐦‍⬛"')
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return

if __name__ == "__main__":
    run_oauth_flow()
