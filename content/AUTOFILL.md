# Auto-fill: keep Metricool full, never repeat a post

Owner's standing rule (3 Dec 2026): **always keep 3 posts per day per brand scheduled, and every post must be different.**

## Brands and slots (Europe/Amsterdam)

| Brand | Metricool brandId | Networks | Daily slots |
|---|---|---|---|
| Kanalo (IPTV player app) | 7872847 | Instagram Reel + TikTok in one post; Facebook Reel as a separate post with the App Store link `https://apps.apple.com/app/id6789590971` | 10:00, 12:00, 18:00 |
| Tablejoy (restaurant reservations) | 8342934 | Facebook Reel + Instagram Reel in one post | 10:00, 13:00, 19:00 |

**Every post is a Reel** (owner, 3 Dec 2026): a vertical 9:16 MP4 video, 1080x1920. Instagram `type: REEL` with `showReelOnFeed: true`, Facebook `type: REEL`, TikTok as a video. Never a photo, carousel, story or plain text post.

Keep every day up to **7 days ahead** filled. A slot counts as filled when a PENDING post exists at that time; a post with status ERROR does not count (re-post it at the next free slot, it was never published).

## Never repeat

- `content/ledger.json` lists every published or scheduled post (brand, date, language, topic, hook, file).
- A new post must have a **topic and a hook that are not in the ledger for that brand**, in any language. Translating an earlier post is a repeat.
- Within one brand, no two posts in the same 7 days may share a topic.
- After scheduling, append every new post to the ledger and commit it.

## How to make the videos

Work on branch `claude/sharp-mccarthy-mds8ys` (fetch and check it out first; push to it). Videos are served to Metricool from
`https://raw.githubusercontent.com/mvanpothoven-pixel/Kanalo-tiktok/claude/sharp-mccarthy-mds8ys/<path>` (commit and push before scheduling).
Python needs `pip install scipy fonttools brotli`.

- **Kanalo:** `kanalo_video.py` with a week spec, written like `weeks/gen-2026-12-03b.py` (new `TIPS`/`H` entries with new copy; scenes: hook, tips, device/phone/photo, end). Languages rotate over nl, en, de, fr, es, it. Follow the content rules in `README.md` (player only, own playlist, no real channels/posters, no free-channels promises). Kanalo facts you may use: free player with no ads and no account; your Xtream login stays on your device; full TV guide (now/next); films & series with posters, continue watching, search; Apple TV, iPhone, iPad; Pro (€0.99/month, €9.99/year, €39.99 lifetime) adds AirPlay, picture-in-picture and QR transfer to Apple TV.
- **Tablejoy:** add a new entry to `SPECS` in `tablejoy_reels.py` (hook in two lines, three points with a sub line) and render it. House style, safe zones and logo are built in. Copy may only state what tablejoy.app says (home, /overstappen, /privacy, pricing): reservations widget in own branding, AI onboarding from a URL, floor plan, guest CRM (allergies, notes, regulars), deposits per card, automatic confirmation/reminder mails, waitlist, experiences & events, online ordering at €0.35 per order (no commission), kitchen screen, POS (early access), Host app for iPhone/iPad/Android, Google reservations, WhatsApp to guests, 5 languages, gift cards (Pro), up to 3 restaurants (Pro), free plan with 75 reservations/month, Starter €49.50, Pro €109.50, first 3 months free (owner, 3 Dec 2026: never say "30 days" or "a month" free any more; large hospitality groups with many venues get the first half year free), no setup costs, cancel monthly, migration of reservations and guests, personal help usually within one working day. Never claim things the site does not say (no "can't be hacked", no "EU-only data", no 2FA).
- Captions: one hook line, the benefit, `tablejoy.app` / App Store link, 4–5 hashtags; a first comment with a question or a soft CTA.

## After each run

Report briefly: which slots were filled, with which topics, and anything that failed (connector, render, Metricool error).
