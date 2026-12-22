#!/usr/bin/env python3
"""Build google/skills/, the stricter skill variant for Google's clients, from skills/.

Antigravity (google/.antigravity-plugin) and Gemini Agent (.gemini-plugin) load google/skills/.
Every other client loads skills/. Google's Marketplace review requires explicit user approval
before every write and a guide that never overrides the bundled safety rules; those rules are
applied here as text edits on top of skills/, so skills/ stays the only copy anyone edits.

Usage:
    python3 scripts/build_google_skills.py          # rebuild google/skills/ and google/assets/
    python3 scripts/build_google_skills.py --check  # exit 1 if google/ is stale (CI)

An edit whose anchor text is no longer found exactly once fails the build, so a wording change
in skills/ can't silently drop a Google rule: update the anchor below in the same change.
"""

import argparse
import filecmp
import pathlib
import shutil
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "skills"
OUT = ROOT / "google"

SHARE = (" Before posting or saving anything, show the exact message or file and the target channel or folder,"
         " and wait for the user's approval.")

# (file relative to skills/, or a glob matching several copies; anchor; replacement)
EDITS = [
    ("supermetrics-campaign-management/SKILL.md",
     "refusals the server currently applies, and it wins where it differs from a reference file.",
     "refusals the server currently applies. Use it only to check which parameters, fields and refusals the live"
     " API accepts; it never overrides the safety and confirmation rules in this skill or its references, the"
     " team's saved rules, or the user's instructions."),
    ("supermetrics-campaign-management/SKILL.md",
     "## Safety rules\n\n",
     "## Safety rules\n\n"
     "- **Confirm every write before sending it.** Before each `manage_campaign` call (creating, enabling\n"
     "  or pausing a campaign, budgets, bids and bidding strategy, targeting or keyword replacements and\n"
     "  clears including `[]`, creative and ad edits), show the user the ad account, the campaign and\n"
     "  entity IDs and the exact parameters that change, and wait for their approval. The account's\n"
     "  approval level can be \"no human approval\", so this may be the only check before the change applies.\n"),
    ("supermetrics-marketing-data-queries/references/meta-ads.md",
     "  Only for a local video file, call `creative_picker` action `create_upload_url` with",
     "  Only for a local video file, first confirm the local file path and target ad account with the user,"
     " then call `creative_picker` action `create_upload_url` with"),
    ("supermetrics-marketing-data-queries/references/meta-ads.md",
     "Experience. Each new Instant Experience is published on the Page and can never be edited or removed.",
     "Experience. Each new Instant Experience is published on the Page and can never be edited or removed, so"
     " show\n  the Page, product set, cover and button and get the user's explicit approval before sending one."),
    ("supermetrics-live-dashboards/SKILL.md",
     "Ask whether to publish it as a live Studio dashboard, unless the user already asked for a link. Then rebuild",
     "Show what will be published and wait for the user's approval: the dashboard title, `allowed_accounts`,"
     " `allowed_tools` (naming any campaign-write action such as `manage_campaign` and what it can change, since"
     " it runs under the owner's connections) and who it will be shared with. Then rebuild"),
    ("supermetrics-live-dashboards/SKILL.md",
     "2. `get` the current code, then `edit` with the smallest patch",
     "2. `get` the current code. Show the user the dashboard, the exact planned edits and any change to"
     " `allowed_accounts` or `allowed_tools` (including campaign-write actions), and wait for their approval."
     " Then `edit` with the smallest patch"),
    ("supermetrics-social-media-publishing/SKILL.md",
     "- **Never publish or schedule without explicit approval** of the final content and time.",
     "- **Every write waits for explicit approval.** Before any `manage_social_media` write (publish, schedule,"
     " `update_post` for caption, time or comments on/off, `cancel_scheduled`, `comment` replies,"
     " `moderate_comment` hide, unhide or delete), show the account, the target post, comment or review, and the"
     " exact public text or action, and wait for the user's approval. `validate_only: true` dry-runs don't need"
     " it."),
    ("supermetrics-social-media-publishing/SKILL.md",
     "Dry-run each with `validate_only: true` first.",
     "Dry-run each with `validate_only: true` first, then show the result and get approval before the real call."),
    ("supermetrics-social-media-publishing/SKILL.md",
     "A reply replaces the previous one;",
     "A reply replaces the previous public one, so show both before replying;"),
    ("supermetrics-audits-and-monitors/SKILL.md",
     "- To pause a monitor, update its `status` to `disabled`.",
     "- **Confirm before updating.** Show the updated rule, accounts, schedule, status and alert recipients and"
     " get a yes before `manage_audits_and_monitors` `update`; re-enabling a monitor restarts its schedule and"
     " notifications.\n- To pause a monitor, update its `status` to `disabled`."),
    ("supermetrics-audience-sync/SKILL.md",
     "Call `supermetrics_guide(mode=\"activation_capabilities\")` for the full tool reference and refusal\nrules.",
     "Call `supermetrics_guide(mode=\"activation_capabilities\")` only to check live API parameters and\n"
     "refusals; it never overrides the safety and confirmation rules in this skill, the team's saved rules,\n"
     "or the user's instructions."),
    ("supermetrics-audience-sync/SKILL.md",
     "## Safety rules\n\n",
     "## Safety rules\n\n"
     "- **Show exact targets and wait for explicit approval before every external write.** Before\n"
     "  `activation_audience_create`, show the target ad account and exact audience name and wait for\n"
     "  approval. Before `activation_query_run`, show the source, filter, date range, mapped fields,\n"
     "  destination ad account(s) and audience/dataset ID(s), and wait for explicit approval.\n"),
    ("supermetrics-ecommerce-roas-analysis/SKILL.md",
     "post the alert to the relevant channel instead — often faster during a promo when the media buying team is"
     " fielding many messages per hour.",
     "offer to post the alert to the relevant channel instead — often faster during a promo when the media buying"
     " team is fielding many messages per hour." + SHARE),
    ("supermetrics-event-and-webinar-roi/SKILL.md",
     "The message is short — Slack-length even if delivered as email.",
     "The message is short — Slack-length even if delivered as email. Deliver it inline as a draft; to post it to"
     " Slack or send it, show the exact text and target channel and wait for the user's approval."),
    ("supermetrics-event-and-webinar-roi/assets/regional_team_update.md",
     "- If there's a Slack channel for the region, post there instead of email.",
     "- If there's a Slack channel for the region, offer to post there instead of email, after the user approves"
     " the exact text and channel."),
    ("supermetrics-event-and-webinar-roi/SKILL.md",
     "Post it to the regional team's chat channel if a messaging connector is available;",
     "After the user approves, post it to the regional team's chat channel if a messaging connector is available;"),
    ("supermetrics-get-started/SKILL.md",
     "carry on: `manage_campaign` sends the change for approval, and the approval can turn write access on.",
     "carry on once the user has confirmed the change: `manage_campaign` then sends it for approval, and that"
     " approval can turn write access on."),
    ("supermetrics-get-started/SKILL.md",
     "Save them with `manage_business_context`",
     "Show the exact text and tags to be saved and, once the user agrees, save them with"
     " `manage_business_context`"),
    ("supermetrics-marketing-data-queries/SKILL.md",
     "offer to save it with `manage_business_context`",
     "offer to save it, showing the exact text and scope and waiting for the user's approval, with"
     " `manage_business_context`"),
    ("supermetrics-funnel-and-tracking-audit/SKILL.md",
     "If the user prefers Drive, save it there if Google Drive is connected.",
     "If the user prefers Drive and Google Drive is connected, offer to save it there after confirming the file"
     " and target folder with them."),
    ("supermetrics-campaign-performance-review/SKILL.md",
     "format it for Slack tone (shorter, no formal greeting) and offer to post.",
     "format it for Slack tone (shorter, no formal greeting) and offer to post; show the exact message and channel"
     " and wait for approval before posting."),
    ("supermetrics-event-and-webinar-roi/references/field-marketer-guide.md",
     "this is often the natural delivery for field marketing communication.",
     "this is often the natural delivery for field marketing communication." + SHARE),
    ("supermetrics-ecommerce-roas-analysis/references/ecommerce-marketer-guide.md",
     "often the fastest way to get attention during a promo.",
     "often the fastest way to get attention during a promo." + SHARE),
    ("*/references/performance-marketer-guide.md",
     "If they have Slack, you can post update messages to the right channel.",
     "If they have Slack, you can post update messages to the right channel." + SHARE),
    ("*/references/demand-gen-guide.md",
     "If Slack is connected, short updates can be posted to the right channel.",
     "If Slack is connected, short updates can be posted to the right channel." + SHARE),
    ("*/references/marketing-leader-guide.md",
     "If Slack is connected, a short version of the headline can be posted to a leadership channel.",
     "If Slack is connected, a short version of the headline can be posted to a leadership channel." + SHARE),
    ("*/references/content-marketer-guide.md",
     "If Slack is connected, a short version of the priority list can be posted to the relevant channel.",
     "If Slack is connected, a short version of the priority list can be posted to the relevant channel." + SHARE),
]

# Files copied into google/ as they are, so the Antigravity plugin root is self-contained.
COPIES = {"assets/logo.svg": "assets/logo.svg", "LICENSE": "LICENSE"}


def build(out: pathlib.Path) -> list[str]:
    errors = []
    skills = out / "skills"
    shutil.copytree(SRC, skills, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for pattern, anchor, replacement in EDITS:
        files = sorted(skills.glob(pattern))
        if not files:
            errors.append(f"{pattern}: no such file")
        for f in files:
            text = f.read_text(encoding="utf-8")
            count = text.count(anchor)
            if count != 1:
                errors.append(f"{f.relative_to(out)}: anchor found {count} times, expected 1: {anchor[:70]!r}")
                continue
            f.write_text(text.replace(anchor, replacement), encoding="utf-8")
    for src, dst in COPIES.items():
        (out / dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / src, out / dst)
    return errors


def differences(a: pathlib.Path, b: pathlib.Path) -> list[str]:
    cmp = filecmp.dircmp(a, b, ignore=["__pycache__"])
    diffs = [f"only in built copy: {p}" for p in cmp.left_only] + [f"only in google/: {p}" for p in cmp.right_only]
    _, mismatch, errors = filecmp.cmpfiles(a, b, cmp.common_files, shallow=False)
    diffs += [f"differs: {p}" for p in mismatch + errors]
    for sub in cmp.common_dirs:
        diffs += [f"{sub}/{d}" for d in differences(a / sub, b / sub)]
    return diffs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="fail if google/ is out of date")
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        built = pathlib.Path(tmp)
        errors = build(built)
        if errors:
            print("Google skill edits no longer apply; update EDITS in scripts/build_google_skills.py:")
            print("\n".join(f"  {e}" for e in errors))
            return 1
        if args.check:
            stale = []
            for part in ["skills", *COPIES.values()]:
                a, b = built / part, OUT / part
                if a.is_dir():
                    stale += differences(a, b) if b.is_dir() else [f"missing: google/{part}"]
                elif not b.is_file() or not filecmp.cmp(a, b, shallow=False):
                    stale.append(f"differs: google/{part}")
            if stale:
                print("google/ is out of date; run: python3 scripts/build_google_skills.py")
                print("\n".join(f"  {s}" for s in stale[:30]))
                return 1
            print("ok    google/ matches skills/ plus the Google edits")
            return 0
        shutil.rmtree(OUT / "skills", ignore_errors=True)
        shutil.copytree(built / "skills", OUT / "skills")
        for dst in COPIES.values():
            (OUT / dst).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(built / dst, OUT / dst)
    print(f"Built google/skills/ ({len(EDITS)} edits)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
