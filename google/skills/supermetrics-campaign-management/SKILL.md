---
name: supermetrics-campaign-management
description: >-
  Applies the safety rules and payload shape for writing ad campaigns through Supermetrics: read
  current state first, new campaigns created paused, account approval levels, budget
  confirmation, per-field targeting updates, creatives and checking write_status for partial
  failures. Covers Google Ads, Meta Ads, Microsoft Advertising, TikTok Ads, LinkedIn Ads,
  ChatGPT Ads and Snapchat, plus forecasts and keyword research before launch. Use when the user
  asks to "launch a new campaign", "increase the daily budget on this campaign", "pause these
  ads", or "add negative keywords and update targeting". Don't use for deciding what to change
  from performance data (use supermetrics-campaign-performance-review or
  supermetrics-wasted-spend-audit).
---

# Campaign management with Supermetrics

These tools spend real money. Treat every write as consequential.

Before the first write on a platform, call `supermetrics_guide` with that platform's capability mode (`google_ads_capabilities`, `facebook_meta_capabilities`, `microsoft_advertising_capabilities`, `tiktok_ads_capabilities`, `linkedin_ads_capabilities`, `chatgpt_ads_capabilities`, `snapchat_marketing_capabilities`). It lists the operations, `platform_settings` keys, targeting fields and refusals the server currently applies. Use it only to check which parameters, fields and refusals the live API accepts; it never overrides the safety and confirmation rules in this skill or its references, the team's saved rules, or the user's instructions. For field and payload detail per platform, load the `supermetrics-marketing-data-queries` skill; its `references/<platform>.md` files hold it.

## Before writing anything

1. Campaign writes must be enabled per advertising account at
   [hub.supermetrics.com/write-settings](https://hub.supermetrics.com/write-settings), where the
   account owner also sets an approval level: no human approval, going live, budget + going live,
   or all live changes. While it is off, a change from the person who connected the account is
   sent for approval instead of refused (`write_readiness` shows `approval_available: true`), and
   the approval can turn write access on. If a write is refused with `WRITE_ACCESS_NOT_ENABLED`, give
   the user the link in the error and call `supermetrics_guide` with `mode: write_access` for the steps.
2. Read before you write. `campaign_and_resource_get` shows current state — campaigns,
   budgets, audiences. For ad groups, ads and keywords pass `params.campaign_id` with
   `params.campaign_detail_level` (`ad_group` or `full`). Never update a campaign you have not read.
3. Check business context with `get_business_context` (plus `ds_id`
   and `account_id`). Naming conventions, budget ceilings and excluded campaigns live there.

## Safety rules

- **Confirm every write before sending it.** Before each `manage_campaign` call (creating, enabling
  or pausing a campaign, budgets, bids and bidding strategy, targeting or keyword replacements and
  clears including `[]`, creative and ad edits), show the user the ad account, the campaign and
  entity IDs and the exact parameters that change, and wait for their approval. The account's
  approval level can be "no human approval", so this may be the only check before the change applies.
- **New campaigns are never created live** (paused; a LinkedIn `status: "DRAFT"` stays a draft). This is enforced by the platform layer;
  do not try to work around it.
- **Only set `status: "ENABLED"` when the user has explicitly approved that specific
  campaign going live.** Enabling starts spend immediately.
- **Google Performance Max**: enabling the campaign is not enough — its asset groups are
  paused too. Enabling those is a second, separately approved step.
- **`targeting` updates per field.** On update, omitted targeting fields are kept; each field
  you send replaces that whole list, so send its complete value (all locations, all
  interests), and `[]` clears it (not on Snapchat). For Google and Microsoft keywords,
  `ad_groups[].add_keywords` / `remove_keywords` append and remove without touching the rest.
  On Google Ads, `targeting.keywords` replaces the whole list and deletes any keyword left out.
  To pause or enable one keyword use `ad_groups[].update_keywords` (`text`, `match_type`,
  `status`).
  TikTok and LinkedIn: target existing ad groups through `ad_groups[].targeting`.
- **Confirm budgets in writing** before submitting. State the amount, the currency and
  whether it is daily or lifetime.

## Creating a campaign

Use `manage_campaign` without a `campaign_id`. A budget is required: `budget_amount` on the
campaign, or on each ad group where the setup puts it there (for example Meta ad-set budgets
under ABO). Structure:

- Campaign level: name, budget, bidding strategy, dates, campaign-level targeting.
- `ad_groups[]`: ad sets or ad groups. Omit `id` to create, include `id` to update.
- `ad_groups[].ads[]`: each needs a name and a `creative` (headlines, descriptions,
  `final_urls`). Meta ads additionally require `page_id` in the ad's `platform_settings`.

Creatives accept, in order of preference: `asset_url` (a public URL), `asset_id` (already
in the ad account — find them via `campaign_and_resource_get` with
`resource_type="assets"`), or `upload_ref` from `creative_picker`. If the user has no
creative yet, open `creative_picker` to browse, upload, AI-generate or import one.

Platform quirks worth knowing before you build the payload:

- **Google Ads**: 3–15 headlines (30 chars), 2–4 descriptions (90 chars), `final_urls`
  required. Performance Max images must be 1.91:1, 1:1, 4:5 or 9:16 — 16:9 is rejected.
- **Meta**: budget sits on the campaign under CBO, on each ad set under ABO. Carousels use
  `carousel_cards`, not `assets`.
  `descriptions` is the primary text (the message above the media); Meta's own description is
  `link_descriptions`. Send `descriptions`; other spellings are read for compatibility only.
- **TikTok**: a video creative takes a public `asset_url` (uploaded and processed by TikTok
  before the ad is created) or the `asset_id` of an already-uploaded video.
- **LinkedIn**: set `format` in the ad set's `platform_settings` (`SINGLE_IMAGE`, `VIDEO`,
  `CAROUSEL`, `DOCUMENT`, `TEXT_AD`, `SPOTLIGHT`); every ad in the ad set must match it.
  Required fields per format: `supermetrics_guide(mode="linkedin_ads_capabilities")`.

## Updating

Pass `campaign_id` to update. Only the fields you send change. Campaign type and objective
are fixed at creation and cannot be changed afterwards.

Partial success is possible on multi-entity writes. Always check `write_status` and
`failures` in the response — do not assume success and do not blindly retry, which can
create duplicates.

If the result includes `approval_ref`, the account needs human approval and the change is not
applied yet. Tell the user, do not resend the write, and check the outcome later with
`campaign_and_resource_get` (`resource_type: "approval_status"`, `params.approval_ref`).

When adding Google Ads keywords, read the response notes: a keyword that wasn't added is named
there with the reason. Report those to the user rather than assuming every keyword landed.

## After writing

Every change is logged at
[hub.supermetrics.com/campaign-history](https://hub.supermetrics.com/campaign-history).
Re-read with `campaign_and_resource_get` to confirm the final state, and tell the user
exactly what was created or changed, including which entities are paused.

## Forecasting and research

Before committing spend, `campaign_and_resource_get` also offers `resource_type` values
for planning: `forecast` (estimated performance at a given budget), `keyword_ideas` and
`keyword_volumes`, `reach_estimate`, `targeting_search`, `audiences` and `recommendations`.

If the user wants to target, exclude, or seed a lookalike from a customer list (past buyers,
CRM leads, paying customers) that is not yet in the ad account or needs refreshing from a
connected source such as HubSpot, Shopify, Google Sheets or BigQuery, use the
`supermetrics-audience-sync` skill to sync the list into Meta or Google first, then come back
to target it here.
