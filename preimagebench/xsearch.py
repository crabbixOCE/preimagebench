"""Read-only X bridge. Its interpreter and session DB stay on the host."""

import asyncio
import json
import os
import sys
from contextlib import aclosing


async def search(request):
    os.environ['TWS_TELEMETRY'] = '0'
    from twscrape import API, set_log_level

    set_log_level('CRITICAL')
    api = API(request['db'], raise_when_no_account=True, wait_timeout=2, wait_interval=1)
    if request['kind'] == 'thread':
        original = await api.tweet_details(int(request['value']))
        if original is None or original.user.protected is not False:
            return []
        posts = api.tweet_thread(original.conversationId, limit=request['limit'])
    else:
        posts = api.search(request['value'], limit=request['limit'])

    results = {}
    if request['kind'] == 'thread':
        results[original.id_str] = record(original)
    async with aclosing(posts):
        async for post in posts:
            if post.user.protected is False:
                results[post.id_str] = record(post)
                if len(results) == request['limit']:
                    break
    return list(results.values())[:request['limit']]


def record(post):
    return {
        'id': post.id_str, 'url': post.url, 'author': post.user.username,
        'posted_at': post.date.isoformat(), 'text': post.rawContent[:5000],
        'conversation_id': post.conversationIdStr,
        'links': [link.url for link in post.links],
        'image_urls': [photo.url for photo in post.media.photos],
    }


def main():
    try:
        request = json.load(sys.stdin)
        response = {'posts': asyncio.run(search(request))}
    except Exception as error:
        # Provider diagnostics can carry session information. Return just the error type.
        response = {'error': f'X search failed: {type(error).__name__}'}
    print(json.dumps(response, ensure_ascii=True))


if __name__ == '__main__':
    main()
