# OptiBot — AI Support Assistant for OptiSigns

An automated pipeline that scrapes the OptiSigns Help Center, converts articles to clean Markdown, and uploads them to an OpenAI Vector Store powering a customer-support chatbot.

---

## How It Works

```
OptiSigns Help Center API
        │
  scraper/fetcher.py      → Pulls the first 30 articles plus the YouTube guide via REST API
        │
  scraper/cleaner.py      → Strips nav/ads from the HTML tree
        │
  scraper/writer.py       → Converts the cleaned HTML → Markdown, adds YAML metadata header, saves as <slug>.md
        │
  uploader/bulk_upload.py  → Calls detect_delta() → upload only new/updated files
        │
  OpenAI Vector Store     → Chunked (max 800 tokens, overlap 400) & embedded automatically
        │
  OpenAI Assistant (OptiBot) → Answers questions using File Search tool
```

---

## Cleaning Strategy

Nav and ads are removed from the **HTML, before conversion**, by structure rather than by link target. Articles put pricing, sign-up and shop links inside real requirements ("Standard Plan or higher"), so filtering Markdown lines by URL deletes content.

- **Removed:** tables of contents (lists where every item is only a `#anchor` link), the "OptiSigns is the leader in…" slogan, `nav`/`script`/`style` elements, empty headings.
- **Kept:** pricing and licensing sections, notes, Related Articles, support contact, links, code blocks, headings, images.
- **Converted:** embedded videos and demos become links, because Markdown would drop them.

---

## Chunking Strategy

Each Zendesk article is uploaded as **one Markdown file**. OpenAI's File Search handles chunking automatically with:
- `max_chunk_size_tokens: 800`
- `chunk_overlap_tokens: 400`

This preserves semantic context per article (step-by-step guides stay intact) and simplifies delta sync — one article = one file to update or delete.

---

## Delta Detection

On every run, the pipeline compares a **SHA-256 hash** of each article's cleaned content against the hash stored as file metadata in the Vector Store. Only files that are **new** or **changed** are uploaded; unchanged articles are skipped.

---

## Setup (Local)

```bash
# 1. Clone & install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.sample .env
# Fill in API_KEY. The commented lines are optional: by default the pipeline uses
# a store named "Rylan" (created on the first run) and the OptiSigns Help Center

# 3. Run
python main.py
```

Tests need no API key:

```bash
pip install -r requirements-dev.txt
pytest
```

---

## Docker

```bash
# 1. Build image
docker build -t rylan-app .

# 2. Run once and exit
docker run -e API_KEY=sk-... rylan-app
```

> **Note:** Never hardcode API keys into the `Dockerfile`. Pass them at runtime with `-e` or `--env-file`.

---

## Project Structure

```
├── main.py                  # Entry point — orchestrates full pipeline
├── scraper/
│   ├── fetcher.py           # Pulls articles from Zendesk API
│   ├── cleaner.py           # Removes nav/ads from HTML
│   └── writer.py            # HTML → Markdown conversion & file output
├── uploader/
│   ├── base.py              # Abstract base class AIKnowledgeBase
│   ├── openai_store.py      # OpenAI Vector Store implementation
│   └── bulk_upload.py       # Delta detection loop + logging
├── init/
│   └── setup_vector_store.py # Finds or creates the Vector Store
├── helpers/
│   └── Logger.py            # Centralized logging configuration
├── tests/                   # Run by GitHub Actions on every pull request
└── .env.sample              # Environment variable template
```

---

## Daily Job Logs

A Cloud Run job on Google Cloud (`europe-west1`), triggered by Cloud Scheduler every day at 06:00 Vietnam time.

- [Run of 2026-12-23](docs/logs/2026-12-23-daily-job.json), started through the scheduler. All 31 articles had already been uploaded, so all were skipped:

```
[Upload] added=0 updated=0 skipped=31
[Upload] Total articles uploaded: 0 | Failed: 0
```

---

## Assistant Demo

Asked in the OpenAI Playground, with File Search attached to the vector store this pipeline fills:

![OptiBot explaining how to show a YouTube video](docs/screenshots/sample-question.png)

The end of the same answer, with the cited article and source file:

![OptiBot linking the article and the Markdown file it used](docs/screenshots/sample-question-citation.png)
