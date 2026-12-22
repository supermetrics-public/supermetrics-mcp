---
name: supermetrics-get-started
description: >-
  Onboards a new Supermetrics user: lists connected data sources, hands over login links to
  connect Google Ads, Meta Ads, GA4, Search Console, Instagram, LinkedIn, TikTok and other
  platforms, then takes the user to a first real result in analysis, campaign management, social
  publishing, syncing customer lists and offline conversions to ad platforms, or a live
  Supermetrics Studio dashboard, and saves their goals and guidelines as business context.
  Also recovers from sign-in, license, trial and "source not connected" errors. Use when the user
  asks "how do I get started with Supermetrics", "what can I do with Supermetrics", "connect my
  Google Ads account", or "why does Supermetrics say I'm not signed in". Don't use for building
  specific data queries once sources are connected (use supermetrics-marketing-data-queries).
---

# Get started with Supermetrics

Get the user from install to a first real result in as few turns as possible. Do each step only if the previous one succeeded. Don't run every step for a user who arrives with a concrete request: connect what that request needs, and go straight to the matching part of step 2.

## 1. See what's connected, and ask what they came for

Call `data_source_discovery` with `compress: true`; `authentication_status` shows what's connected.

- **Auth error:** the Supermetrics sign-in has expired. Ask the user to reconnect Supermetrics in their AI app's connector settings, then wait. Never ask for an API key or password in chat.
- **License or trial error (here or later):** don't loop on sign-in. Say so plainly and follow the note in the response; `supermetrics_guide` with `mode: license_and_trials` has the details.

On success, if some sources are connected, list them in one short list grouped as **ads**, **analytics & sales**, and **social**, not the full catalogue of available sources. If nothing is connected yet, the usual case for a new user, skip the list.

When suggesting a platform to connect, start from the ones that work best for a first result: Google Ads, Meta Ads, Google Analytics 4 and Google Search Console; for social, Instagram, Facebook Insights, LinkedIn pages, TikTok, YouTube and Google Business Profile; for other ads, LinkedIn Ads, TikTok Ads and Microsoft Ads.

Then tell them briefly what they can do, in your own words and relating it to what's connected, and let them say what they want. The main capabilities:

- **Analyse performance:** spend, conversions, ROAS and traffic, across channels
- **Manage campaigns:** budgets, bids, pausing, targeting and new campaigns
- **Publish social posts:** post, schedule and reply to comments on Instagram, LinkedIn pages, TikTok and Google Business Profile
- **Sync audiences and conversions:** send customer lists (emails or phone numbers) from a connected source to Meta Custom Audiences or Google Customer Match, or send offline CRM conversions to Meta CAPI
- **Live dashboards:** shareable Supermetrics Studio pages that stay up to date

Once they say what they want, ask which platform it should use if that isn't clear (for example Google Ads or Meta Ads for campaigns, Instagram or LinkedIn for social). Call `data_source_discovery` with its `ds_id`; when the platform isn't connected, the response includes a login link. Hand over the link and wait. Never describe clicking through menus. For connection trouble, `supermetrics_guide` with `mode: connect_data_source`.

## 2. First result

### Analyse performance
Run one small report straight away: last 7 days vs the previous 7 for spend, clicks, conversions and cost per conversion (sessions and conversions for GA4; clicks, impressions and position for Search Console; reach and engagement for social accounts). Show a compact table or chart, and call out the one change that matters most.

### Manage campaigns
1. List campaigns with `campaign_and_resource_get` for the chosen account, with last-7-day spend from `data_query`.
2. Check `campaign_and_resource_get` with `resource_type: write_readiness`. If write access is off and the blocker has `approval_available: true`, carry on once the user has confirmed the change: `manage_campaign` then sends it for approval, and that approval can turn write access on. Otherwise give the user the blocker's link: only the person who connected the account can turn write access on. Never change it yourself. Reading still works meanwhile.
3. Offer one concrete, low-risk change based on the data (pause a zero-conversion campaign, shift budget to the best CPA). Confirm with the user before any write, and check `write_status` afterwards. For a new ad or a creative refresh, `creative_picker` lets the user upload an image or video, or generate one with AI, and see it before it's used.

### Publish social posts
1. `accounts_discovery` for the platform (`IGI`, `LIP`, `TIKBA` or `GMB`); confirm the account if there are several.
2. Show the last few posts' engagement from `data_query` on the same `ds_id`.
3. Offer to draft a post or reply to recent comments. For the post's image or video, `creative_picker` lets the user upload one or generate it with AI, and see it first. The user approves the exact post before it's published. Once it's out, give the link to the post; for a scheduled post, the time it goes out.

### Live dashboard
Ask which question it should answer (weekly paid media, budget pacing, social growth). Prove the data with one `data_query`, show a static preview in chat, and on a yes publish with `manage_dashboards`. Give the link and one sentence on how to use it.

### Sync audiences and conversions
Ask which connected source holds the customer list or offline conversions and whether they are sending to Meta or Google. Follow the `supermetrics-audience-sync` skill: pick fields with `field_discovery` (never pull raw emails or phone numbers into chat), confirm the target audience or Meta dataset and the add-only / privacy rules, save, then confirm before running.

## 3. Save their goals and guidelines

After the first result, ask once what they're working towards and any rules to follow: goals such as target CPA or ROAS, monthly budget, posting frequency or follower goal; guidelines such as brand voice, campaign naming, campaigns to exclude from reports or hashtag rules. Show the exact text and tags to be saved and, once the user agrees, save them with `manage_business_context` (`action: save`, `context_text`, and `tags` such as `targets`, `brand-language` or `naming-conventions`) so later work follows them. Skip what's already saved.

## 4. Point to what's next

Suggest three follow-ups that cross into the other capabilities, based on what they connected, for example: after an analysis, "pause the campaigns wasting spend" and "turn this into a live dashboard"; after a social post, "which posts drove the most engagement last month"; after a campaign change, "a pacing dashboard to watch the effect".

## If something fails

At any step, read the error message first: most say what to fix, and some carry a note or hint to follow. Fix the cause and retry, for example with a corrected field, date range or account. If it still fails, `supermetrics_guide` has a troubleshooting guide for the common problems (such as `connect_data_source`, `no_data`, `query_errors`, `write_access` and `social_publishing`); walk the user through the matching one. Only if that doesn't solve it, offer a support ticket with `contact_supermetrics`, and open it once the user agrees, saying what was tried.
