import asyncio, os, json, re
import feedparser
from aiogram import Bot
from aiogram.enums import ParseMode

BOT_TOKEN  = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]
STATE = "state.json"

FEEDS = [
    "https://habr.com/ru/rss/best/daily/",
    "https://hnrss.org/best",
    "https://www.producthunt.com/feed",
    "https://tproger.ru/feed/",
]

def load():
    return set(json.load(open(STATE))) if os.path.exists(STATE) else set()

def save(s):
    json.dump(list(s)[-2000:], open(STATE, "w"))

def clean(h, n=700):
    t = re.sub(r"<[^>]+>", "", h or "").replace("&nbsp;"," ").strip()
    return (t[:n].rsplit(" ",1)[0] + "…") if len(t) > n else t

async def main():
    seen = load()
    bot = Bot(BOT_TOKEN)
    posted = 0
    for url in FEEDS:
        try:
            feed = feedparser.parse(url)
        except Exception:
            continue
        for e in feed.entries:
            link = e.get("link")
            if not link or link in seen:
                continue
            text = f"<b>{e.get('title','').strip()}</b>\n\n{clean(e.get('summary',''))}\n\n<a href='{link}'>Источник</a>"
            try:
                await bot.send_message(CHANNEL_ID, text, parse_mode=ParseMode.HTML)
                seen.add(link)
                posted += 1
                if posted >= 2:
                    break
            except Exception as ex:
                print("err:", ex)
        if posted >= 2:
            break
    save(seen)
    await bot.session.close()
    print("posted:", posted)

asyncio.run(main())
