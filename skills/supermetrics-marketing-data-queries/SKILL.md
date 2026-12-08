---
name: supermetrics-marketing-data-queries
description: >-
  Queries live marketing data with the Supermetrics data_query tool without failed queries:
  data_source_discovery, accounts_discovery and field_discovery, report types, date ranges,
  period comparisons, filters, polling get_async_query_results, reading results by field ID and
  fixing errors or empty results. Covers Google Ads, Meta Ads, GA4, LinkedIn Ads, TikTok Ads,
  Microsoft Advertising, Instagram, Shopify, HubSpot, Search Console and every other connected
  source, with per-platform field references. Use when the user asks "pull last month's spend and
  conversions from Meta", "compare Google Ads clicks to the previous period", "show GA4 sessions
  by source", or "why did my query return no data". Don't use for first-time setup or connecting
  a source (use supermetrics-get-started) or for changing campaigns (use
  supermetrics-campaign-management).
---

# Querying marketing data with Supermetrics

Never answer a performance question from memory. Supermetrics returns live data — query it.


## Platform references

Before querying one of these platforms, read its reference file for field IDs, report types, combinations that fail and data-freshness lags:

| Platform | Reference |
|---|---|
| Google Ads (`AW`) | [references/google-ads.md](references/google-ads.md) |
| Meta Ads (`FA`) | [references/meta-ads.md](references/meta-ads.md) |
| Google Analytics 4 (`GAWA`) | [references/google-analytics-4.md](references/google-analytics-4.md) |
| LinkedIn Ads (`LIA`) | [references/linkedin-ads.md](references/linkedin-ads.md) |
| TikTok Ads (`TIK`) | [references/tiktok-ads.md](references/tiktok-ads.md) |
| Microsoft Advertising (`AC`) | [references/microsoft-ads.md](references/microsoft-ads.md) |
| Instagram Insights (`IGI`) | [references/instagram-insights.md](references/instagram-insights.md) |

For any other source, use the workflow below with `field_discovery`.

## The workflow

Follow these steps in order. Skipping discovery is the most common cause of failed queries.

1. **`data_source_discovery()`** — list sources and their auth status. Pick the one the
   user means. If they say "Facebook" or "Meta", that is `FA`; "Google Ads" is `AW`;
   "GA4" is `GAWA`.
2. **`data_source_discovery(ds_id=X)`** — read that source's configuration before
   querying. It tells you what the next steps must be:
   - `has_account_list: true` → call `accounts_discovery(ds_id=X)` for account IDs and pass them in
     `ds_accounts`, which is then required. `ALL_ACCOUNTS` covers every account of the login and can be
     slow or rate-limited, so use it only when the user asks for all accounts.
   - `has_report_type_selection: true` → choose a `report_type` and pass it in `settings`. If that
     report type has `is_free_text_account_required`, put the user's free-text identifier (a page
     alias, URL or profile name) in `ds_accounts` instead of an account ID.
   - `has_fields: true` → call `field_discovery(ds_id=X)` to get valid field IDs.
   - `is_date_range_required: true` → set a date range (nearly always true).
3. **`field_discovery(ds_id=X, filter="...")`** — filter rather than dumping every field.
   `filter="cost,click,conversion"` is far more useful than the full catalogue.
4. **`data_query(...)`** — dimensions before metrics in `fields`. All fields must belong
   to the same report type. `ds_accounts` and the date range are root-level parameters
   (`date_range_type`, plus `start_date`/`end_date` for `custom`), never entries in `settings`.
5. **`get_async_query_results(schedule_id=...)`** — if the query returns a schedule ID
   instead of rows, poll immediately and keep polling until `completed`. If it ends `failed`, read
   `error` and call `supermetrics_guide` with `mode: query_errors` before retrying.

## Business context

Before analyzing a specific account, call `get_business_context`
with the `ds_id` (plus `account_id` where relevant). Teams store reporting conventions
there — which campaigns to exclude, which attribution window to use, how to segment.
Applying them is the difference between a correct answer and a plausible one.

If the user states a durable preference mid-conversation ("always exclude brand
campaigns", "we report in EUR"), offer to save it with `manage_business_context` (`action: "save"`, `context_text`, `tags`, plus
`ds_id`/`account_id` to scope it to a source or account).

## Writing good queries

- **Dates**: pass `date_range_type` at the top level, not inside `settings`, where it is ignored.
  Prefer relative ranges (`last_30_days`, `last_month`, `this_month_inc`); append `_inc` to include
  the current period. For anything relative to "now", call `get_today` first — do not assume the date.
- **Comparisons**: `compare_type="prev_range"` or `"prev_year"` answers "how does that
  compare?" in one query instead of two. Other values: `prev_year_weekday`, or `custom` with
  `compare_start_date`/`compare_end_date`. `compare_show` picks `perc_change` (default),
  `abs_change` or `value`.
- **Filters**: `filters="country == US AND clicks > 100"`. Operators include `==`, `!=`,
  `>`, `>=`, `=@` (contains), `=~` (regex), `[]` (in list).
- **Row limits**: default is 1000. Raise `max_rows` for long date ranges broken out by day.

## Reading results

Pass `compress: true` on `data_query` and `get_async_query_results`: `data` then comes back as a compact
text table whose columns are the requested field IDs, which costs far fewer tokens. Without it, rows come
back as a 2D array: row 0 is display headers, rows 1+ are data. Either way, map columns by
`requested_field_ids`, **not** by the row-0 labels — the labels are human-readable names
that differ from field IDs (`screenPageViews` displays as "Views"), so matching on labels
silently reads the wrong column.

**Check `canonical_field_ids` too.** Supermetrics resolves loose field names through an alias
layer, so a name you guessed can succeed while quietly returning a *different* metric instead of
erroring — asking Meta Ads for `purchases` returns `action_omni_purchase` (web, app and in-store),
not website purchases. When `canonical_field_ids` is present and differs from what you requested,
report the metric that actually came back.

Values may be strings. Parse numbers before arithmetic. An empty cell is `null`, not zero — say
"no data" rather than reporting it as a zero.

If the response carries a `currency_recommendation`, the monetary columns have no currency attached.
Add the currency dimension it names before stating an amount.

## Interpreting, not just reporting

A table is not an answer. After retrieving data:

- Lead with what changed and why it matters, not with the numbers.
- Compare against a baseline — prior period, prior year, or the account average.
- Flag anomalies: sudden CPA moves, campaigns with spend but no conversions, sources
  whose data ends before the requested range (often a broken connection, not a real zero).
- Say when a number is unreliable — GA4 sampling, incomplete last day, thresholding.

## When something fails

Call `supermetrics_guide` with the matching `mode` before escalating: `no_data`,
`data_discrepancies`, `ga4_data`, `query_errors`, `reconnect`, `prioritized_accounts`,
`quotas_and_limits`. Most failures are configuration, not bugs, and the guide resolves
them without a support ticket.
