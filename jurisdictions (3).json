# Balcony Solar Beat

A public, consumer-focused tracker for U.S. balcony and plug-in solar. It automatically researches legal status, legislation, suitable microinverters and portable panels, and useful explainers; publishes structured datasets; and deploys a static dashboard to GitHub Pages.

The project does not require a manually prepared baseline. Its first successful research run creates the baseline automatically, and later daily runs update it.

## What it covers

- All 50 states and Washington, DC
- Puerto Rico, U.S. Virgin Islands, Guam, Northern Mariana Islands, and American Samoa
- Residential use in government-owned or privatized housing on U.S. military installations
- State, territorial, and federal balcony-solar legislation
- Microinverters and portable panels plausibly suitable for residential plug-in solar
- Consumer explainers, safety reporting, cautionary tales, success stories, and innovative uses

The legal map uses four deliberately conservative statuses:

- **Authorized:** Statewide law or regulation clearly authorizes a qualifying residential plug-in photovoltaic system through a normal branch-circuit receptacle without the conventional rooftop interconnection process.
- **Under consideration:** An active bill, formal study, or rulemaking has a verified start date and primary source.
- **Expressly prohibited:** An authoritative source expressly prohibits the practice.
- **No clear statewide determination:** The available evidence does not justify one of the other classifications.

## Repository layout

| Path | Purpose |
|---|---|
| `config.py` | Jurisdictions, scope, definitions, searches, and research rules |
| `fetch_intel.py` | Automatic bootstrap, daily research, validation, merging, and publishing |
| `data/jurisdictions.json` | Durable legal-status and military-housing records |
| `data/legislation.json` | Durable bill and regulatory-measure tracker |
| `data/products.json` | Durable suitable-product tracker |
| `data/articles.json` | Durable consumer article library |
| `intel_feed.json` | Compact latest-update feed |
| `docs/` | Static GitHub Pages site and published copies of the datasets |
| `.github/workflows/daily_intel.yml` | Daily research, commit, and deployment workflow |
| `.github/workflows/deploy_pages.yml` | GitHub Pages deployment for ordinary site changes |

## GitHub setup

### 1. Create and push the repository

Push this project to a GitHub repository with `main` as its default branch.

### 2. Add the API secret

In **Settings → Secrets and variables → Actions → Secrets**, add:

| Name | Value |
|---|---|
| `OPENAI_API_KEY` | An OpenAI API key with access to the Responses API and web search |

Optionally add an Actions variable named `OPENAI_MODEL`. If omitted, the workflow uses `gpt-5.6-terra`.

### 3. Enable GitHub Pages

In **Settings → Pages**, choose **GitHub Actions** as the publishing source.

The deployment workflow publishes the contents of `docs/`. No Streamlit server is needed.

### 4. Run the automatic baseline

Open **Actions → Daily Balcony Solar Research → Run workflow**. The workflow will:

1. Enumerate every configured jurisdiction automatically.
2. Research and validate the initial legal baseline.
3. Generate all four durable datasets.
4. Commit the generated data and dated feed snapshot.
5. Publish the public site.

No manual dataset seeding is required. Jurisdictions without sufficient primary evidence remain gray until stronger evidence is found.

### 5. Enable completion notifications

Enable email or web notifications for **Actions** in your GitHub notification settings. GitHub sends scheduled-workflow completion notifications to the user who most recently modified the workflow’s cron schedule.

The daily job runs at **6:07 AM America/Los_Angeles**, using GitHub’s timezone-aware schedule. It can also be run manually from the Actions tab.

> GitHub automatically disables scheduled workflows in public repositories after 60 days without repository activity. Re-enable the workflow from the Actions tab if that occurs.

## Local use

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Create the empty dataset structure without making API calls:

```bash
python fetch_intel.py --init-only
```

Run the complete automatic research process:

```bash
python fetch_intel.py
```

Preview the site locally:

```bash
python -m http.server 8000 --directory docs
```

Then open `http://localhost:8000`.

Run the validation suite:

```bash
python -m unittest discover -s tests -v
```

## Research safeguards

- Legal conclusions require a qualifying primary source.
- Legal status also requires a supported legalization date.
- Under-consideration status requires an active measure and introduction/start date.
- Silence, ambiguous reporting, and utility-specific rules are not treated as statewide authorization.
- Manufacturer documentation may support specifications but is labeled separately from independent reporting.
- Source URLs and last-verification dates are retained in the public data.
- The site provides general information, not legal or electrical advice.

## Newsletter status

Newsletter collection and delivery are intentionally deferred. A future version can offer daily or weekly subscriptions without changing the four durable datasets or the daily research workflow.
