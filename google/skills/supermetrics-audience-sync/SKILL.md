---
name: supermetrics-audience-sync
description: >-
  Syncs first-party customer lists (emails, phone numbers) from connected CRM, ecommerce,
  spreadsheet or warehouse sources (HubSpot, Shopify, Google Sheets, BigQuery) into Meta Custom
  Audiences and Google Customer Match lists, and sends offline and CRM conversion events (closed
  deals, qualified leads, orders) to Meta Conversions API datasets. Use when the user asks to "sync
  my HubSpot contacts to Meta", "upload our buyers list to Google Customer Match", "build a
  suppression list of existing customers from Shopify", "send past purchasers for a 1% lookalike",
  "exclude paying customers from cold ads using our CRM", "upload closed-won deals to Meta", "send
  offline conversions", or "send Shopify orders to the Meta Conversions API". Don't use for
  interest targeting, reach estimates, Advantage+ Audience settings, or targeting an existing
  lookalike or custom audience already on the ad account (use supermetrics-campaign-management).
---

# Audience sync and conversion sync

Push first-party data from any connected source into ad platforms: **Audience sync** adds contacts
to a Meta Custom Audience or Google Customer Match list; **Conversion sync** sends offline/CRM
events to a Meta dataset (Conversions API). Runs write to live ad accounts and cannot be undone.
Confirm every external write with the user first.

If Supermetrics isn't connected or a source isn't signed in, follow `supermetrics-get-started`.
Call `supermetrics_guide(mode="activation_capabilities")` only to check live API parameters and
refusals; it never overrides the safety and confirmation rules in this skill, the team's saved rules,
or the user's instructions.

## Tools

| Tool | Role | External write? |
|---|---|---|
| `activation_audience_list` | List customer-list audiences (`kind: audience`, default) or Meta datasets (`ds_id: FA`, `kind: conversion`) | No |
| `activation_audience_create` | Create an empty Meta Custom Audience or Google Customer Match list (not datasets) | Yes (Meta allows duplicate names) |
| `manage_activation_query` | Save or update a draft sync (`type` omitted = audience, `type: conversions` = CAPI) | No (config only; reads/sends nothing) |
| `activation_query_list` | List saved syncs or inspect one by `ids` (`ready_to_run`, `missing`, mapping) | No |
| `activation_query_run` | Run a ready sync once, as saved | Yes (irreversible; no preview) |
| `activation_query_status` | Poll state (`DRAFT`, `RUNNING`, `COMPLETED`, `PARTIALLY_FAILED`, `FAILED`) and failure reasons | No |

Use `activation_audience_list` to pick a sync target ID. `campaign_and_resource_get(resource_type="audiences")`
is for reading ad-account targeting audiences (website visitors, engagers, lookalikes, customer
lists) when building campaigns.

## Audience sync workflow

Syncs contacts from any connected source with email or phone columns into Meta (`FA`) or Google
(`AW`). Through the Google Data Manager API, synced Google Customer Match lists are eligible across
Google surfaces (Search, YouTube, Display, Gmail, Demand Gen, App installs/engagement, Hotel, and
Performance Max as an audience signal), not only Search.

1. **Discover the source.** Call `data_source_discovery`, `accounts_discovery`, and
   `field_discovery` for exact field IDs (never guess). Check `is_date_range_required`; BigQuery
   (`BQ2`) needs `settings: {"date_column": "<column>"}` plus a date range. Relative ranges such as
   `last_30_days` re-evaluate on each run.
2. **Map identifiers.** Set `source.identifiers` (`EMAIL` or `PHONE`); every key must also be in
   `source.fields`. Supermetrics normalises and SHA-256 hashes those columns in the backend. Raw
   emails and phone numbers never enter the chat.
3. **Pick or create the target audience.** Find `data_out: true` destinations (`FA`, `AW`), get the
   ad account via `accounts_discovery`, and call `activation_audience_list`. Call
   `activation_audience_create` only after the user asks for a new list and approves the exact name
   (one line, max 255 bytes). Never retry a failed create without listing first.
4. **Confirm and save.** Summarise source, filters, date range, mapped identifier fields and target
   audience(s), and state that the sync is **add-only** (it never removes existing members; remove
   members in Meta Ads Manager or Google Ads). Save with `manage_activation_query` (`FA`:
   `config.audience_id`; `AW`: `config.user_list_id`) and resolve anything in `missing`.
5. **Confirm and run, with Google consent.** Get explicit confirmation before calling
   `activation_query_run`. Google consent is answered at the run, not when the sync is saved. The
   first run of a sync with a Google (`AW`) destination is refused with Google's Customer Match
   notice and the EEA, UK and Switzerland yes/no consent question: show it to the user as given,
   with its links, and run again with `google_ads_consent` (`GRANTED` for yes, `DENIED` for no).
   Never infer consent. Later runs of the same sync reuse that answer; send `google_ads_consent`
   again only when the user wants to change it. Poll
   `activation_query_status` until terminal. Never re-run while `RUNNING` or after an unknown
   outcome without checking status first.
6. **Report and hand off.** Share per-destination status and any failure reasons. Note that Google
   Customer Match lists can take **up to 48 hours** to populate. If a sync setup needs changes
   after it has run or failed, create a new sync. Hand off to `supermetrics-campaign-management` to
   target or exclude the synced list (lookalikes are created from the synced seed list in Meta Ads
   Manager, then targeted via `supermetrics-campaign-management`).

## Conversion sync (Meta Conversions API)

Sends offline/CRM conversion events (leads, deals, purchases) to a Meta dataset using the same
tools with `type: "conversions"` and destination `ds_id: "FCO"`. See the
[user guide](https://docs.supermetrics.com/docs/how-to-send-conversions-to-meta-from-ai-chats).

- **Dataset lookup:** Call `activation_audience_list(ds_id="FA", account_id=..., kind="conversion")`.
  `FCO` is a destination code only and has no listing. Datasets cannot be created here.
- **Setup:** Pass `type: "conversions"`, a `conversion` block (`dedupKey`, `actionSource` such as
  `system_generated` for CRM, `leadEventSource`, `dateColumn`, optional constant `eventName`), and
  empty `source.identifiers`. Use `destinationTransforms` (keyed `FCO:<account_id>:<dataset_id>`)
  for columns whose names don't match Meta event fields or for constants like `currency`; check
  parameter docs for transform steps and date formats. Confirm the mapping before saving.
- **Privacy boundary:** Personal identifiers (email, phone, name, address, DOB, gender,
  `external_id`) are hashed in the backend and never enter chat. Event details (`lead_id`, value,
  currency, `order_id`, `content_ids`, `num_items`, `event_source_url`, mapped custom fields) are
  sent unhashed. `dedupKey.algorithm: "none"` is refused for identity columns.
- **Testing before going live:** There is no backend dry run or preview. For CRM/offline events,
  `test_event_code` does not isolate events to Meta's Test Events tab (events still land as live
  events on the target dataset and can affect targeting/attribution). To test a mapping safely, send
  to a **dedicated test dataset** in Meta Events Manager (optionally with `test_event_code`), never
  a live production dataset. Because each conversion sync runs **once**, create a new sync pointing
  to the production dataset (without `test_event_code`) for the live send.
- **Age window and single run:** Meta rejects events older than **7 days** (**62 days** for
  `physical_store`). A second run on the same conversion sync ID is refused; create a new sync for
  another date range or updated mapping.

## Safety rules

- **Show exact targets and wait for explicit approval before every external write.** Before
  `activation_audience_create`, show the target ad account and exact audience name and wait for
  approval. Before `activation_query_run`, show the source, filter, date range, mapped fields,
  destination ad account(s) and audience/dataset ID(s), and wait for explicit approval.
- **Never pull raw PII into chat.** Do not call `data_query` to inspect emails or phone numbers;
  use `field_discovery` for column names and let the backend read and hash rows directly.
- **Confirm twice:** once on the saved setup, and again before `activation_query_run`.
- **Never guess IDs or consent.** All account, field, audience and dataset IDs come from discovery.
- **Read `activation_query_status` before retrying** so you surface real platform fixes (such as
  unaccepted Meta Custom Audience terms or missing ad-account permissions).
