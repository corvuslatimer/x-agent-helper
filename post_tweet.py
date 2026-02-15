#!/usr/bin/env python3
"""
Post to X (Twitter) using Tweepy with OAuth 1.0a
Usage: 
  python3 post_tweet.py "Your tweet text here"
  python3 post_tweet.py --reply-to TWEET_ID "Your reply text"

Credentials are loaded from ~/.config/x-agent/credentials.json
Run oauth_flow.py first to set up credentials.
"""

import tweepy
import sys
import argparse
import json
import os
from pathlib import Path

def load_credentials():
    """Load X API credentials from config file"""
    config_path = Path.home() / '.config' / 'x-agent' / 'credentials.json'
    
    if not config_path.exists():
        print(f"❌ Credentials not found at {config_path}")
        print("Run oauth_flow.py first to authenticate with X")
        sys.exit(1)
    
    with open(config_path, 'r') as f:
        return json.load(f)

def post_tweet(text, reply_to=None):
    """Post a tweet or reply using Tweepy v2"""
    try:
        creds = load_credentials()
        
        # Authenticate using v2 Client with OAuth 1.0a
        client = tweepy.Client(
            consumer_key=creds['consumer_key'],
            consumer_secret=creds['consumer_secret'],
            access_token=creds['access_token'],
            access_token_secret=creds['access_token_secret']
        )
        
        # Post tweet using v2 API
        if reply_to:
            response = client.create_tweet(text=text, in_reply_to_tweet_id=reply_to)
        else:
            response = client.create_tweet(text=text)
            
        tweet_id = response.data['id']
        username = creds.get('username', 'YourUsername')
        
        if reply_to:
            print(f"✅ Reply posted successfully!")
        else:
            print(f"✅ Tweet posted successfully!")
        print(f"URL: https://x.com/{username}/status/{tweet_id}")
        return response
        
    except Exception as e:
        print(f"❌ Error posting tweet: {e}")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Post a tweet or reply to X')
    parser.add_argument('text', help='Tweet text')
    parser.add_argument('--reply-to', help='Tweet ID to reply to', default=None)
    
    args = parser.parse_args()
    post_tweet(args.text, args.reply_to)
