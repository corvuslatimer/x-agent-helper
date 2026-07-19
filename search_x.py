#!/usr/bin/env python3
"""Search X/Twitter using RapidAPI twitter241 or Xquik.

Usage:
  python3 search_x.py <query> [--count N] [--type Top|Latest]
"""

import argparse
from urllib.parse import urljoin

import requests
from credentials import load_credentials, require_fields


def _xquik_url(base_url: str, path: str) -> str:
    return urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))


def _xquik_headers(creds):
    return {"x-api-key": creds["xquik_api_key"]}


def _normalize_xquik_tweet(tweet):
    author = tweet.get("author") or {}
    screen_name = author.get("username") or tweet.get("username") or "unknown"
    tweet_id = str(tweet.get("id", ""))
    return {
        "id": tweet_id,
        "author": screen_name,
        "name": author.get("name") or screen_name,
        "text": tweet.get("text", ""),
        "likes": tweet.get("likeCount", tweet.get("likes", 0)) or 0,
        "retweets": tweet.get("retweetCount", tweet.get("retweets", 0)) or 0,
        "replies": tweet.get("replyCount", tweet.get("replies", 0)) or 0,
        "url": f"https://x.com/{screen_name}/status/{tweet_id}",
    }


def _extract_xquik_tweets(data):
    if isinstance(data, list):
        return data
    if not isinstance(data, dict):
        return []
    for key in ("tweets", "data", "results", "items"):
        value = data.get(key)
        if isinstance(value, list):
            return value
        if isinstance(value, dict):
            nested = _extract_xquik_tweets(value)
            if nested:
                return nested
    return []


def search_tweets_xquik(query: str, count: int = 10, search_type: str = "Top"):
    creds = load_credentials()
    require_fields(
        creds,
        ["xquik_api_key", "xquik_base_url"],
        hint="Set XQUIK_API_KEY and X_SEARCH_BACKEND=xquik in env or credentials.json",
    )

    url = _xquik_url(creds["xquik_base_url"], "/x/tweets/search")
    params = {
        "q": query,
        "limit": count,
        "queryType": "Latest" if search_type == "Latest" else "Top",
    }

    r = requests.get(url, headers=_xquik_headers(creds), params=params, timeout=30)
    r.raise_for_status()
    return [_normalize_xquik_tweet(tweet) for tweet in _extract_xquik_tweets(r.json())]


def search_tweets(query: str, count: int = 10, search_type: str = "Top"):
    creds = load_credentials()
    backend = (creds.get("x_search_backend") or "rapidapi").lower()
    if backend == "xquik":
        return search_tweets_xquik(query, count, search_type)
    if backend != "rapidapi":
        raise SystemExit("X_SEARCH_BACKEND must be rapidapi or xquik")

    require_fields(
        creds,
        ["rapidapi_key", "rapidapi_host"],
        hint="Set RAPIDAPI_KEY (and optionally RAPIDAPI_HOST) in env or credentials.json",
    )

    url = f"https://{creds['rapidapi_host']}/search"
    headers = {
        "x-rapidapi-key": creds["rapidapi_key"],
        "x-rapidapi-host": creds["rapidapi_host"],
    }
    params = {"query": query, "count": count, "type": search_type}

    r = requests.get(url, headers=headers, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()

    tweets = []
    instructions = data.get("result", {}).get("timeline", {}).get("instructions", [])
    for instruction in instructions:
        for entry in instruction.get("entries", []):
            result = (
                entry.get("content", {})
                .get("itemContent", {})
                .get("tweet_results", {})
                .get("result", {})
            )
            if result.get("__typename") != "Tweet":
                continue

            user = result.get("core", {}).get("user_results", {}).get("result", {})
            screen_name = user.get("core", {}).get("screen_name", "unknown")
            name = user.get("core", {}).get("name", screen_name)
            legacy = result.get("legacy", {})
            tweet_id = result.get("rest_id", "")
            tweets.append(
                {
                    "id": tweet_id,
                    "author": screen_name,
                    "name": name,
                    "text": legacy.get("full_text", ""),
                    "likes": legacy.get("favorite_count", 0),
                    "retweets": legacy.get("retweet_count", 0),
                    "replies": legacy.get("reply_count", 0),
                    "url": f"https://x.com/{screen_name}/status/{tweet_id}",
                }
            )
    return tweets


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Search X via RapidAPI")
    parser.add_argument("query")
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--type", choices=["Top", "Latest"], default="Top")
    args = parser.parse_args()

    for i, tweet in enumerate(search_tweets(args.query, args.count, args.type), 1):
        print(f"{i}. @{tweet['author']} ({tweet['name']})")
        print(f"   {tweet['text'][:120]}{'...' if len(tweet['text']) > 120 else ''}")
        print(f"   ❤️ {tweet['likes']} | 🔄 {tweet['retweets']} | 💬 {tweet['replies']}")
        print(f"   {tweet['url']}\n")
