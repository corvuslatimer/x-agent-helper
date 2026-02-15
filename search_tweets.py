#!/usr/bin/env python3
"""
Search tweets using X API v2

Usage:
  python3 search_tweets.py "search query" --limit 10
  python3 search_tweets.py "AI agents" --no-crypto

Credentials are loaded from ~/.config/x-agent/credentials.json
"""

import tweepy
import sys
import argparse
import json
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

def search_tweets(query, max_results=10, exclude_crypto=False):
    """Search for tweets matching query"""
    try:
        creds = load_credentials()
        
        # Authenticate using v2 Client
        client = tweepy.Client(
            consumer_key=creds['consumer_key'],
            consumer_secret=creds['consumer_secret'],
            access_token=creds['access_token'],
            access_token_secret=creds['access_token_secret']
        )
        
        # Add filters
        search_query = query
        if exclude_crypto:
            search_query += " -crypto -token -airdrop -giveaway"
        search_query += " -is:retweet lang:en"
        
        # Search tweets
        response = client.search_recent_tweets(
            query=search_query,
            max_results=max_results,
            tweet_fields=['created_at', 'public_metrics', 'author_id'],
            expansions=['author_id'],
            user_fields=['username', 'name']
        )
        
        if not response.data:
            print(f"No tweets found for: {query}")
            return []
        
        # Build user lookup
        users = {user.id: user for user in response.includes['users']}
        
        # Format results
        results = []
        for tweet in response.data:
            author = users[tweet.author_id]
            results.append({
                'id': tweet.id,
                'text': tweet.text,
                'author': author.username,
                'author_name': author.name,
                'likes': tweet.public_metrics['like_count'],
                'retweets': tweet.public_metrics['retweet_count'],
                'url': f"https://x.com/{author.username}/status/{tweet.id}"
            })
        
        return results
        
    except Exception as e:
        print(f"❌ Error searching tweets: {e}")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Search tweets on X')
    parser.add_argument('query', help='Search query')
    parser.add_argument('--limit', type=int, default=10, help='Max results (default: 10)')
    parser.add_argument('--no-crypto', action='store_true', help='Exclude crypto spam')
    
    args = parser.parse_args()
    
    results = search_tweets(args.query, args.limit, args.no_crypto)
    
    for i, tweet in enumerate(results, 1):
        print(f"\n{i}. @{tweet['author']} ({tweet['author_name']})")
        print(f"   {tweet['text'][:150]}{'...' if len(tweet['text']) > 150 else ''}")
        print(f"   ❤️ {tweet['likes']} | 🔄 {tweet['retweets']}")
        print(f"   🔗 {tweet['url']}")
