# x-agent-helper 🐦⬛

Twitter/X helper scripts for agents.

## What’s included

- `post_tweet.py` - post tweets/replies via OAuth 1.0a (Tweepy)
- `search_x.py` - search tweets via RapidAPI `twitter241` or Xquik
- `get_tweet.py` - fetch single tweet details via RapidAPI or Xquik
- `check_missed_mentions.py` - backup mention checker based on search
- `search_tweets.py` - backward-compatible wrapper to `search_x.py`
- `oauth_flow.py` - legacy OAuth helper
- `credentials.py` - centralized credential loader (env + config files)

## Security model (clean push)

No credentials are hardcoded in scripts.

Credentials are loaded in this order:
1. Environment variables
2. `~/.config/x-agent-helper/credentials.json`
3. `~/.config/x-agent/credentials.json` (legacy)

## Required credentials

For posting:
- `X_CONSUMER_KEY`
- `X_CONSUMER_SECRET`
- `X_ACCESS_TOKEN`
- `X_ACCESS_TOKEN_SECRET`

For RapidAPI search/get:
- `RAPIDAPI_KEY`
- `RAPIDAPI_HOST` (optional, default: `twitter241.p.rapidapi.com`)

Optional Xquik read backend for search/get:
- `X_SEARCH_BACKEND=xquik`
- `XQUIK_API_KEY`
- `XQUIK_BASE_URL` (optional, default: `https://xquik.com/api/v1`)

## Quick start

```bash
git clone https://github.com/corvuslatimer/x-agent-helper
cd x-agent-helper
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### Post a tweet

```bash
python3 post_tweet.py "Hello from an agent"
python3 post_tweet.py --reply-to 1234567890 "Reply text"
```

### Search X

```bash
python3 search_x.py "@CorvusLatimer" --count 20 --type Latest
```

### Search with Xquik

```bash
export X_SEARCH_BACKEND=xquik
export XQUIK_API_KEY="YOUR_XQUIK_API_KEY"
python3 search_x.py "@CorvusLatimer" --count 20 --type Latest
python3 get_tweet.py 1234567890123456789
```

See the [Xquik API documentation](https://docs.xquik.com/api-reference/overview)
for endpoint details.

### Get one tweet

```bash
python3 get_tweet.py 1234567890123456789
```

### Check missed mentions

```bash
python3 check_missed_mentions.py
```

## Example credentials file

Use `config.example.json` as a template and save real credentials to:

`~/.config/x-agent-helper/credentials.json`

Never commit real keys.

Xquik is an independent third-party service. Not affiliated with X Corp. "Twitter" and "X" are trademarks of X Corp.
