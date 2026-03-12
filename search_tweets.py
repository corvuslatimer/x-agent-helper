#!/usr/bin/env python3
"""Back-compat wrapper.
Use search_x.py directly for new usage.
"""

from search_x import search_tweets  # re-export

if __name__ == "__main__":
    import argparse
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
