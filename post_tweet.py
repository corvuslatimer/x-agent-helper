#!/usr/bin/env python3
"""Post to X (Twitter) using Tweepy + OAuth 1.0a.

Usage:
  python3 post_tweet.py "Your tweet text"
  python3 post_tweet.py --reply-to TWEET_ID "Your reply text"
"""

import argparse
import sys
import tweepy
from credentials import load_credentials, require_fields


def post_tweet(text: str, reply_to: str | None = None):
    creds = load_credentials()
    require_fields(
        creds,
        ["consumer_key", "consumer_secret", "access_token", "access_token_secret"],
        hint=(
            "Set env vars X_CONSUMER_KEY/X_CONSUMER_SECRET/X_ACCESS_TOKEN/X_ACCESS_TOKEN_SECRET "
            "or store them in ~/.config/x-agent-helper/credentials.json"
        ),
    )

    client = tweepy.Client(
        consumer_key=creds["consumer_key"],
        consumer_secret=creds["consumer_secret"],
        access_token=creds["access_token"],
        access_token_secret=creds["access_token_secret"],
    )

    try:
        if reply_to:
            response = client.create_tweet(text=text, in_reply_to_tweet_id=reply_to)
        else:
            response = client.create_tweet(text=text)
        tweet_id = response.data["id"]
        print(f"OK: https://x.com/i/web/status/{tweet_id}")
        return response
    except Exception as e:
        print(f"ERROR posting tweet: {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Post tweet/reply")
    parser.add_argument("text", help="Tweet text")
    parser.add_argument("--reply-to", default=None, help="Tweet ID to reply to")
    args = parser.parse_args()
    post_tweet(args.text, reply_to=args.reply_to)
