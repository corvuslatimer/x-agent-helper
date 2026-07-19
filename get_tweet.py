#!/usr/bin/env python3
"""Get tweet details using RapidAPI twitter241 or Xquik.

Usage:
  python3 get_tweet.py <tweet_id>
"""

import sys
import requests
from credentials import load_credentials, require_fields
from search_x import _normalize_xquik_tweet, _xquik_headers, _xquik_url


def _print_tweet(tweet):
    print(f"@{tweet['author']} ({tweet['name']}):")
    print(tweet["text"])
    print(f"\n❤️ {tweet['likes']} | 🔄 {tweet['retweets']} | 💬 {tweet['replies']}")
    print(f"URL: {tweet['url']}")


def get_tweet_xquik(tweet_id: str):
    creds = load_credentials()
    require_fields(
        creds,
        ["xquik_api_key", "xquik_base_url"],
        hint="Set XQUIK_API_KEY and X_SEARCH_BACKEND=xquik in env or credentials.json",
    )

    url = _xquik_url(creds["xquik_base_url"], f"/x/tweets/{tweet_id}")
    r = requests.get(url, headers=_xquik_headers(creds), timeout=30)
    r.raise_for_status()
    data = r.json()
    payload = data if isinstance(data, dict) else {}
    tweet_data = payload.get("tweet", {})
    if isinstance(tweet_data, dict):
        tweet_data = {**tweet_data, "author": payload.get("author", {})}
    else:
        tweet_data = {}
    tweet = _normalize_xquik_tweet(tweet_data)
    _print_tweet(tweet)
    return data


def get_tweet(tweet_id: str):
    creds = load_credentials()
    backend = (creds.get("x_search_backend") or "rapidapi").lower()
    if backend == "xquik":
        return get_tweet_xquik(tweet_id)
    if backend != "rapidapi":
        raise SystemExit("X_SEARCH_BACKEND must be rapidapi or xquik")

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

    _print_tweet(
        {
            "author": screen_name,
            "name": name,
            "text": text,
            "likes": likes,
            "retweets": retweets,
            "replies": replies,
            "url": f"https://x.com/{screen_name}/status/{tweet_id}",
        }
    )
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 get_tweet.py <tweet_id>")
        sys.exit(1)
    get_tweet(sys.argv[1])
