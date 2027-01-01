# Changelog

Changes to the manifests and documentation in this repository.

This is not the changelog for the Supermetrics MCP server itself — the server is hosted and updates
continuously. For tool, data source and capability changes, see
[mcp.supermetrics.com/changelog](https://mcp.supermetrics.com/changelog).

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this repository
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `README.md`: Agent Foundation (a13n) MCP setup section.

### Changed

- `supermetrics-campaign-management` skill: links to `supermetrics-audience-sync` for offline and CRM conversion syncs to Meta.
- `supermetrics-audience-sync` skill: links to the Meta conversion sync user guide. The description adds conversion sync triggers ("upload closed-won deals to Meta", "send offline conversions", "send Shopify orders to the Meta Conversions API") in place of the list of Google surfaces, which stays in the skill body, and the display name is now "Audience & Conversion Sync".
- `supermetrics-audience-sync` skill: Google consent is answered on a sync's first run (`activation_query_run` with `google_ads_consent`) instead of when the sync is set up, and later runs of the same sync reuse the answer.
- `supermetrics-marketing-data-queries` skill (Meta Ads reference): Collection ad covers accept `photo_id`, `image_hash`, `image_url`, `video_id` or `upload_ref`; `image_hash` and `image_url` covers upload to the Page as unpublished Page photos not shown on the Page.

## [2.7.0] - 2026-12-22

### Added

- `supermetrics-audience-sync` skill: covers syncing first-party customer lists to Meta Custom Audiences and Google Customer Match, and sending offline/CRM conversion events to Meta Conversions API datasets.

### Changed

- `supermetrics-campaign-management` skill: links to `supermetrics-audience-sync` when a user wants to target, exclude, or seed a lookalike from a customer list that needs syncing or refreshing from a connected source.
- `supermetrics-get-started` skill: lists audience and conversion sync alongside the existing capabilities.
- `supermetrics-event-and-webinar-roi` skill: the regional team update is delivered as a draft and posted to
  Slack only after the user approves the exact text and channel.
- Antigravity and Gemini Agent plugins (`google/`): getting started confirms a campaign change before sending it for approval, and saving team
  guidelines with `manage_business_context` shows the exact text first. `google/` now carries its own `LICENSE`.

### Fixed

- `search_term_auditor.py`, `event_pipeline_tracker.py`: CSV exports also neutralise formulas behind leading
  spaces or line breaks, and values such as `+inf`, `-nan` or `+1_000` that spreadsheets don't read as numbers.

## [2.6.0] - 2026-12-21

### Changed

- Antigravity and Gemini Agent plugins (`google/`): load `google/skills/`, a generated copy of the skills with
  the approval rules Google's Marketplace review requires: explicit approval, showing the target and the exact
  change, before every `manage_campaign` create or update, new Meta Collection Instant Experiences and local
  video uploads, `manage_dashboards` publish and edit, every `manage_social_media` write, monitor updates and
  posting to Slack or saving to Google Drive; `supermetrics_guide` never overrides the bundled safety rules.
  `scripts/build_google_skills.py` builds it from `skills/`, and CI fails when it is stale. Other clients keep
  the skills unchanged. The Antigravity manifest moved to `google/.antigravity-plugin/plugin.json`.

### Fixed

- Helper scripts: CSV exports neutralise cells that spreadsheets would run as formulas
  (`search_term_auditor.py`, `event_pipeline_tracker.py`); `budget_optimizer.py` no longer proposes more
  than the target spend when channels hit their lower shift cap; `unit_economics.py` no longer reports
  payback over 24 months for recent cohorts.

## [2.5.0] - 2026-12-17

### Added

- Antigravity plugin (`.antigravity-plugin/plugin.json`, `mcp_config.json`): packages the server and all
  bundled skills for the Antigravity Marketplace, with a logo and three starter prompts. Sign-in uses
  Antigravity's standard OAuth flow (DCR or CIMD), so no client ID is shipped.

### Changed

- Cursor / Grok Bot plugin (`.cursor-plugin/plugin.json`, `mcp.json`, `assets/logo.svg`): align manifest with Cursor's plugin schema (`author.email`, `logo`, `category`, `tags`), add `mcp.json` with `"placement": "server"` for Grok Bot hosted MCP support, and add a square logo asset.
- `supermetrics-marketing-data-queries` skill (Meta Ads reference): ad set placements can be set per platform with
  `facebook_positions`, `instagram_positions`, `messenger_positions`, `audience_network_positions` and
  `threads_positions`; lists their values (including `biz_disco_feed`, `reels_overlay`, `messenger_home`,
  Audience Network `instream_video`) and Meta's dependency rules, that reads return both shapes, and that
  `placements` also takes `notification` and `explore_home`.
- `SECURITY.md`, `README.md` and `llms.txt`: state Supermetrics' certifications (ISO 27001, yearly SOC 2
  Type II audit, GDPR and CCPA) and how credentials and campaign changes are handled, with a link to
  the security overview at supermetrics.com/security.
- `supermetrics-marketing-data-queries` skill (Meta Ads reference): Meta Collection ads can be created through
  `manage_campaign` with `creative.collection_properties`; the write-back section lists the keys and notes that
  each new Instant Experience is published on the Page and cannot be edited or removed.
- `supermetrics-get-started` and `supermetrics-campaign-management` skills: with write access off,
  a campaign change that can be sent for approval (`approval_available: true` in `write_readiness`)
  goes ahead to the approval link instead of sending the user to the write settings first.
- `supermetrics-audits-and-monitors` skill: monitors also cover LinkedIn Ads (metrics, landing
  page and naming convention checks).
- `supermetrics-audits-and-monitors` skill: audits also cover ChatGPT Ads accounts.
- `supermetrics-audits-and-monitors` skill: monitors also cover ChatGPT Ads, TikTok Ads and
  Snapchat Marketing (metrics, landing page and naming convention checks), Facebook Insights
  (metrics and post link checks), Instagram Insights (metrics and profile website checks) and
  YouTube (metrics on a channel or its videos).
- The `instagram_insights` tool is no longer listed by the server: it duplicated `data_query`. The
  skills, README and GEMINI.md now point to `data_query` with `ds_id` `IGI` (or `FB`, `FA`, `IGPD2`).

## [2.4.0] - 2026-11-25

### Changed

- `supermetrics-get-started` skill: no separate sign-in step; after showing what's connected (if
  anything) it describes what the user can do (analyse performance, manage campaigns, publish social
  posts, live Studio dashboards), lets them choose, and gives each a short first-result path. It
  suggests the platforms that work best for a first result, gets login links from
  `data_source_discovery`, saves goals and guidelines, and ends with how to troubleshoot: error
  message, retry, troubleshooting guide, then a support ticket as the last resort.
- `supermetrics-audits-and-monitors` skill: audits also cover TikTok Ads and Microsoft Ads accounts.
- `supermetrics-audits-and-monitors` skill: monitors also cover Microsoft Ads (metrics, landing
  page and naming convention checks).
- Campaign and query skills: a LinkedIn campaign created with `status: "DRAFT"` stays a draft; new
  campaigns are described as never created live rather than always paused.

## [2.3.0] - 2026-11-18

### Changed

- Campaign and query skills: LinkedIn ads are no longer single image only; the ad set's `format` picks
  video, carousel, document, text or Spotlight ads, and `object_story_id` sponsors an existing post.
- `supermetrics-campaign-management` skill: loads `supermetrics-marketing-data-queries` for per-platform
  detail instead of pointing at its files; explains a write held for approval (`approval_ref`, checked
  with `resource_type: "approval_status"`) and the `write_access` guide for refused writes; reads ad
  groups and ads with `params.campaign_id` and `params.campaign_detail_level`.
- `supermetrics-social-media-publishing` skill: `validate_only` dry runs cover every write except
  `cancel_scheduled`; the best-time-to-post query names `ds_accounts` and a root-level `date_range_type`.
- `supermetrics-get-started` skill: saving goals includes `context_text` and `tags`; inviting a colleague
  uses `manage_user_and_team` (`action: invite_member`), sent after the user approves the link.
- Platform references in `supermetrics-marketing-data-queries`: each recommends `compress: true` and
  stops polling on a `failed` query. Meta video creatives lead with a public `asset_url` or existing
  `asset_id`; the upload-URL flow is for local files only.
- `GEMINI.md` and `llms.txt` list all 23 server tools.

### Fixed

- Campaign skill and TikTok reference: a TikTok video ad accepts a public `asset_url`, not only an
  `asset_id`.
- Campaign skill and Meta reference: a budget can sit on each ad group (Meta ABO ad sets) instead of the
  campaign.
- Instagram reference: organic posting, scheduling and comments go through `manage_social_media`; only
  Insights data is read-only.
- Query skill: business context is read with `get_business_context` and saved with
  `manage_business_context` (`action: "save"`, `context_text`, `tags`); `GEMINI.md` no longer says
  `manage_business_context` reads it.
- Audits skill: `health_check` requires `params.campaign_id`.

## [2.2.0] - 2026-11-18

### Changed

- Query skill: recommends `compress: true` (a field-ID text table, far fewer tokens) and says to call
  `supermetrics_guide` with `mode: query_errors` when a query ends `failed`.
- Campaign skill: before the first write on a platform, call `supermetrics_guide` with that platform's
  capability mode; it overrides the static reference files where they differ.
- TikTok reference: "at least one metric in `fields`" replaces the internal `min_metrics: 1` wording.
  Instagram reference: `hour` exists only with `online_followers`.
- `supermetrics-get-started` mentions `get_support_tickets`, and `supermetrics-funnel-and-tracking-audit`
  uses `marketing_utilities` (`link_check`, `utm_parse`) to confirm suspected UTM breaks.
- `supermetrics-social-media-publishing` skill: TikTok Organic (`TIKBA`) is covered — content types, the
  username as `account_id`, background publishing and moderation, `video_id` for comments and post IDs.
- `supermetrics-marketing-data-queries` skill: account IDs go in `ds_accounts` (required when
  `has_account_list` is true, `ALL_ACCOUNTS` only on request), a report type that needs a free-text
  identifier takes it in `ds_accounts`, and the date range and `ds_accounts` are root-level parameters
  rather than `settings` entries.
- `supermetrics-audits-and-monitors` skill: audits also cover Snapchat Marketing accounts.
- `supermetrics-audits-and-monitors` skill: audits also cover LinkedIn Ads accounts.
- `supermetrics-audits-and-monitors` skill: monitors also cover Google Display & Video 360 (metrics and naming
  convention), and schedule options come from the data source's schema.
- Meta reference (`supermetrics-marketing-data-queries`): Advantage+ placements is on only while `platforms`,
  `devices`, `placements` and `excluded_placements` are unset, and sending any of them turns it off; a local video file goes
  through `creative_picker` `create_upload_url` (with a video `content_type` and `size`) and its `upload_ref`.
- Meta reference: `placements` and `excluded_placements` no longer say they need `platforms`. While an ad set has no
  platform list, they set Facebook and Instagram positions and Meta's other default platforms still apply; sending
  `platforms` narrows delivery to the platforms named.

## [2.1.0] - 2026-11-10

### Added

- `supermetrics-social-media-publishing` skill: publishes and schedules Instagram, LinkedIn page and Google Business
  Profile posts, manages scheduled posts, replies to and moderates comments and reviews, and finds the best time to
  post. Every post needs the user's approval and a dry run (`validate_only`) first.
- `supermetrics-audits-and-monitors` skill: runs a one-off Google Ads or Meta Ads account audit, and creates, runs and
  updates scheduled monitors (metric thresholds on Google Ads, Meta Ads and GA4, landing page checks, naming
  convention checks) that alert by email or Slack.

## [2.0.0] - 2026-11-11

### Added

- `.gemini-plugin/plugin.json`, a plugin manifest in the Gemini plugin format, listing the skills and the server.
- CI checks every skill against the plugin directory rules: name equals its folder and starts with `supermetrics-`,
  description of at most 1,024 characters, `SKILL.md` within 500 lines and under 3,000 words, and the same version in
  every manifest.
- `live-dashboards` skill: plans, builds and publishes live Supermetrics Studio dashboards, including dashboards
  with campaign actions (pause or enable a campaign, change a budget). It covers when to offer a dashboard, how to
  plan it and what makes it useful, and defers the code details to the `manage_dashboards` tool instructions.
- Each skill has an `agents/openai.yaml` with a display name, short description, starter prompt and icon, so the
  skills show readable names in ChatGPT and Codex.

### Changed

- **Breaking:** every skill name now starts with `supermetrics-` (for example `campaign-management` is now
  `supermetrics-campaign-management`), as plugin directories require brand-prefixed skill names. Scripts or
  instructions that refer to a skill by its old name need updating.
- Skill descriptions now list the requests each skill is for, in quotes, and name the skill to use instead for
  nearby requests, so the right skill is picked more often.
- The four longest skills (`supermetrics-event-and-webinar-roi`, `supermetrics-ecommerce-roas-analysis`,
  `supermetrics-seo-and-content-performance`, `supermetrics-executive-marketing-report`) keep their workflow steps in
  `SKILL.md` and move the detailed output specifications to `references/`, read only when that workflow runs.
- TikTok reference (`marketing-data-queries`): states the minimum daily budget per currency (also for LIFETIME
  budgets), that `FOLLOWERS` is a goal billed as `OCPM`, that other billing with `CONVERT` or `FOLLOWERS` and a
  `REACH` ad group without `frequency` are refused, that `CUSTOMIZED_USER` identities are refused, and how to list
  identities (`asset_type='identity'`).
- Skills restructured into thirteen focused skills, one per job, so each is matched to the right request:
  `get-started`, `marketing-data-queries` (replaces `marketing-data-analysis` and the seven connector skills,
  which are now its per-platform references), `campaign-management`, `wasted-spend-audit`,
  `ad-creative-performance`, `campaign-performance-review`, `budget-pacing-allocation`,
  `ecommerce-roas-analysis`, `executive-marketing-report`, `funnel-and-tracking-audit`, `b2b-pipeline-analysis`,
  `seo-and-content-performance` and `event-and-webinar-roi`, with helper scripts and report templates.
- TikTok reference (`marketing-data-queries`): to track a `CLICK` ad group with a pixel, set it on each ad as
  `platform_settings.tracking_pixel_id` (the numeric pixel id); an ad group `pixel_id` with goal `CLICK` is sent
  to its new ads that way. On an existing ad the pixel changes only together with a creative change.
- TikTok reference (`marketing-data-queries`): `locations` takes country codes or TikTok numeric location ids
  (not city names or GeoNames ids), and `location_details` is not supported.
- Skill reference guides no longer name Claude-only features (artifacts, Recharts, `ask_user_input_v0`,
  `AskUserQuestion`); they describe the same steps in client-neutral terms, as the ChatGPT plugin directory requires.

### Fixed

- `tiktok-ads`: campaign writes name the values TikTok accepts — `objective_type` `WEB_CONVERSIONS`,
  `optimization_goal` `SHOW` and `CONVERT` (not `IMPRESSION`/`CONVERSION`), `pixel_event` examples
  (`SHOPPING`, `ON_WEB_CART`, `ON_WEB_REGISTER`) and the `billing_event` for each goal, including `OCPM`.
- Skills: campaign `targeting` updates are described as per-field (omitted fields are kept, a sent
  field replaces that list), matching the server, instead of "replaces, never merges". Same fix in
  the README and `GEMINI.md`.
- Skills: the Google Ads keyword note now points to the response notes, which name any keyword that
  wasn't added, instead of a blanket "verify in the UI".
- `tiktok-ads`: removed `engagement_rate` from standard-report examples; it exists only on Smart+
  report types and fails beside `ad_id`.
- `instagram-insights`: removed the non-existent `hour` dimension, and split `followers_count` out of
  the account-overview example, where it returned nulls.
- Skills: replaced stale per-connector field counts.

## [1.1.0] - 2026-09-28

### Added

- Seven connector skills: `google-ads`, `meta-ads`, `google-analytics-4`, `linkedin-ads`,
  `tiktok-ads`, `microsoft-ads` and `instagram-insights`.
- Bluesky Public Data in the README data source list.
- README: the `manage_dashboards` `list` action, `manage_user_and_team` log-out, and links to the
  health check and Swagger 2.0 specification.

### Changed

- Snapchat Ads added wherever campaign-write platforms are listed.
- Connector counts removed from the README, `llms.txt`, `GEMINI.md`, skills and every manifest
  description. The live count changes as connectors are added; the tools report the current list.

## [1.0.0] - 2026-09-10

### Added

- `server.json` for the official [MCP Registry](https://registry.modelcontextprotocol.io/), declaring
  `com.supermetrics/mcp` as a remote `streamable-http` server.
- Plugin manifests for Claude Code (`.claude-plugin/`), Codex (`.codex-plugin/`) and Cursor
  (`.cursor-plugin/`).
- Client configurations for VS Code (`.vscode/mcp.json`), Gemini CLI (`gemini-extension.json` with
  `GEMINI.md`) and generic MCP clients (`.mcp.json`).
- Two bundled skills: `marketing-data-analysis` and `campaign-management`.
- One-click install badges for Cursor and VS Code.
- Continuous validation workflow: JSON parse checks, required-manifest checks, server URL
  consistency, and a daily endpoint health check.
- Issue templates routing account and billing questions to Supermetrics support and product ideas to
  the public wishlist.

[2.7.0]: https://github.com/supermetrics-public/supermetrics-mcp/releases/tag/v2.7.0
[2.6.0]: https://github.com/supermetrics-public/supermetrics-mcp/releases/tag/v2.6.0
[2.5.0]: https://github.com/supermetrics-public/supermetrics-mcp/releases/tag/v2.5.0
[2.4.0]: https://github.com/supermetrics-public/supermetrics-mcp/releases/tag/v2.4.0
[2.3.0]: https://github.com/supermetrics-public/supermetrics-mcp/releases/tag/v2.3.0
[2.2.0]: https://github.com/supermetrics-public/supermetrics-mcp/releases/tag/v2.2.0
[2.1.0]: https://github.com/supermetrics-public/supermetrics-mcp/releases/tag/v2.1.0
[2.0.0]: https://github.com/supermetrics-public/supermetrics-mcp/releases/tag/v2.0.0
[1.1.0]: https://github.com/supermetrics-public/supermetrics-mcp/compare/v1.0.0...main
[1.0.0]: https://github.com/supermetrics-public/supermetrics-mcp/releases/tag/v1.0.0
