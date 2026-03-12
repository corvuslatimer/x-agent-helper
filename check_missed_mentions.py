#!/usr/bin/env python3
"""Backup mention check using search API.

Compares mention snowflake timestamps with a local marker file
to show only new mentions.
"""

import os
from datetime import datetime, timezone
from search_x import search_tweets

LAST_CHECK_FILE = os.path.expanduser("~/.config/x-agent-helper/.last_mention_check")


def get_last_check_time() -> int:
    if os.path.exists(LAST_CHECK_FILE):
        with open(LAST_CHECK_FILE, "r") as f:
            return int(f.read().strip())
    return 0


def save_check_time() -> None:
    os.makedirs(os.path.dirname(LAST_CHECK_FILE), exist_ok=True)
    with open(LAST_CHECK_FILE, "w") as f:
        f.write(str(int(datetime.now(timezone.utc).timestamp())))


def check_mentions(handle: str = "CorvusLatimer"):
    mentions = search_tweets(f"@{handle}", count=20, search_type="Latest")
    last_check = get_last_check_time()
    new_mentions = []

    for tweet in mentions:
        if tweet["author"].lower() == handle.lower():
            continue
        tweet_id = int(tweet["id"])
        tweet_time = ((tweet_id >> 22) + 1288834974657) / 1000
        if tweet_time > last_check:
            new_mentions.append(tweet)

    save_check_time()

    if new_mentions:
        print(f"Found {len(new_mentions)} new mentions:")
        for m in new_mentions:
            print(f"\n@{m['author']}: {m['text'][:90]}...")
            print(f"{m['url']}")
    else:
        print("No new mentions.")

    return new_mentions


if __name__ == "__main__":
    check_mentions()
