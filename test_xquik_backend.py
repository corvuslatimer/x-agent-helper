import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import credentials
import get_tweet
import search_x


class XquikBackendTests(unittest.TestCase):
    def test_current_credentials_override_legacy_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            current = root / "current.json"
            legacy = root / "legacy.json"
            current.write_text(json.dumps({"xquik_api_key": "current"}))
            legacy.write_text(json.dumps({"xquik_api_key": "legacy"}))

            with (
                patch.object(credentials, "_PATHS", [current, legacy]),
                patch.dict(os.environ, {}, clear=True),
            ):
                loaded = credentials.load_credentials()

        self.assertEqual(loaded["xquik_api_key"], "current")

    @patch("search_x.requests.get")
    @patch("search_x.load_credentials")
    def test_search_uses_xquik_contract(self, load_credentials, request_get):
        load_credentials.return_value = {
            "xquik_api_key": "test-key",
            "xquik_base_url": "https://xquik.com/api/v1",
        }
        response = Mock()
        response.json.return_value = {
            "tweets": [
                {
                    "id": "123",
                    "text": "Example",
                    "likeCount": 4,
                    "retweetCount": 3,
                    "replyCount": 2,
                    "author": {"username": "example", "name": "Example User"},
                }
            ]
        }
        request_get.return_value = response

        result = search_x.search_tweets_xquik("xquik", 5, "Latest")

        request_get.assert_called_once_with(
            "https://xquik.com/api/v1/x/tweets/search",
            headers={"x-api-key": "test-key"},
            params={"q": "xquik", "limit": 5, "queryType": "Latest"},
            timeout=30,
        )
        response.raise_for_status.assert_called_once_with()
        self.assertEqual(result[0]["author"], "example")
        self.assertEqual(result[0]["likes"], 4)

    @patch("get_tweet._print_tweet")
    @patch("get_tweet.requests.get")
    @patch("get_tweet.load_credentials")
    def test_get_tweet_combines_tweet_and_author(
        self, load_credentials, request_get, print_tweet
    ):
        load_credentials.return_value = {
            "xquik_api_key": "test-key",
            "xquik_base_url": "https://xquik.com/api/v1/",
        }
        payload = {
            "tweet": {
                "id": "123",
                "text": "Example",
                "likeCount": 4,
                "retweetCount": 3,
                "replyCount": 2,
            },
            "author": {"username": "example", "name": "Example User"},
        }
        response = Mock()
        response.json.return_value = payload
        request_get.return_value = response

        result = get_tweet.get_tweet_xquik("123")

        request_get.assert_called_once_with(
            "https://xquik.com/api/v1/x/tweets/123",
            headers={"x-api-key": "test-key"},
            timeout=30,
        )
        response.raise_for_status.assert_called_once_with()
        print_tweet.assert_called_once_with(
            {
                "id": "123",
                "author": "example",
                "name": "Example User",
                "text": "Example",
                "likes": 4,
                "retweets": 3,
                "replies": 2,
                "url": "https://x.com/example/status/123",
            }
        )
        self.assertEqual(result, payload)


if __name__ == "__main__":
    unittest.main()
