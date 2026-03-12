#!/usr/bin/env python3
"""Get tweet details using RapidAPI twitter241.

Usage:
  python3 get_tweet.py <tweet_id>
"""

import sys
import requests
from credentials import load_credentials, require_fields


def get_tweet(tweet_id: str):
    creds = load_credentials()
    require_fields(
        creds,
        ["rapidapi_key", "rapidapi_host"],
        hint="Set RAPIDAPI_KEY (and optionally RAPIDAPI_HOST) in env or credentials.json",
    )

    url = f"https://{creds['rapidapi_host']}/tweet-v2"
    headers = {
        "x-rapidapi-key": creds["rapidapi_key"],
        "x-rapidapi-host": creds["rapidapi_host"],
    }
    params = {"pid": str(tweet_id)}

    r = requests.get(url, headers=headers, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()

    result = data.get("result", {}).get("tweetResult", {}).get("result", {})
    user = result.get("core", {}).get("user_results", {}).get("result", {})
    screen_name = user.get("core", {}).get("screen_name", "unknown")
    name = user.get("core", {}).get("name", screen_name)

    legacy = result.get("legacy", {})
    text = legacy.get("full_text", "")
    likes = legacy.get("favorite_count", 0)
    retweets = legacy.get("retweet_count", 0)
    replies = legacy.get("reply_count", 0)

    print(f"@{screen_name} ({name}):")
    print(text)
    print(f"\n❤️ {likes} | 🔄 {retweets} | 💬 {replies}")
    print(f"URL: https://x.com/{screen_name}/status/{tweet_id}")
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 get_tweet.py <tweet_id>")
        sys.exit(1)
    get_tweet(sys.argv[1])
