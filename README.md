# Mass Hiring / Scale-Up Signal Detector

## Setup and Run

This project is a Python 3 serverless-style backend that detects public mass hiring signals for target companies and writes structured JSON records.

Requirements:
- Python 3.10 or newer
- Internet access for live Google News RSS runs
- Optional: Serverless Framework if you want to invoke the Lambda-style handler locally

Install:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run with live public RSS data:

```bash
python handler.py Groundworks Cognizant Thrivent TSMC --output signals_output.json
```

Run from a company list:

```bash
python handler.py --input-file sample_companies.txt --output signals_output.json
```

Run the reliable demo fixture:

```bash
python handler.py --fixture fixtures/sample_items.json --output sample_output/signals_output.json
```

Run tests:

```bash
python -m unittest discover -s tests
```

The output records follow the required JSON shape:

```json
{
  "company": "Example Corp",
  "signal_type": "large_hiring_wave",
  "source_url": "https://...",
  "matched_keywords": ["hiring", "expansion"],
  "signal_score": 82,
  "detected_at": "2026-06-03T12:00:00+00:00",
  "reason": "Plain language explanation of why this was surfaced"
}
```

For Serverless Framework compatibility, `serverless.yml` points to `handler.lambda_handler`. The function accepts an event like:

```json
{
  "companies": ["Groundworks", "Cognizant"],
  "rss_limit": 8,
  "per_company_limit": 3,
  "enrich_articles": false
}
```

## Data Ingestion Approach

The primary ingestion source is Google News RSS because it is public, free, requires no API key, and is easy to query per target company. For each company, the system builds a query combining the exact company name with hiring-related terms such as hiring, hires, recruitment, expansion, jobs, and campus drive.

The live pipeline is:

1. Accept company names through CLI arguments, a text file, or the Lambda-style event.
2. Query Google News RSS for each company.
3. Parse RSS item title, description, source, URL, and published date.
4. Optionally fetch article page text with `--enrich-articles`.
5. Score each item and write ranked JSON records.

I used RSS title and description as the default signal surface because it is faster and more reliable than scraping arbitrary news websites. Many publisher pages block automated requests, vary HTML heavily, or require consent pages. The optional enrichment step exists for cases where the RSS snippet is too thin, but the system does not depend on it.

The fixture in `fixtures/sample_items.json` is included only for repeatable demo/testing. It is based on public hiring announcements and articles from sources such as PR Newswire, Business Wire/FinancialContent, CIOL, and Taiwan News. Live runs still use public RSS fetching.

## Scoring Logic

Scores are deterministic and range from 0 to 100. The detector does not call an LLM or any AI API at runtime.

The score starts with a small base value, then adds or subtracts evidence:

- Hiring keywords: terms such as hiring, recruitment, expansion, jobs, campus drive, engineering hiring.
- Strong intent phrases: plans to hire, will hire, create jobs, mass hiring, workforce expansion.
- Numeric hiring signals: 500+, 1000+, and 10000+ hiring-related numbers receive increasing bonuses.
- Recency: recent RSS items receive a small bonus; older items receive less or may be penalized.
- Source quality: known newswire or reputable news domains receive a modest bonus.
- Company relevance: items that mention the target company receive a bonus.
- Noise penalties: hiring freeze, layoffs, job cuts, scam, rumor, and similar terms reduce the score.

Interpretation:

- 80-100: strong signal. The item has clear hiring intent, numeric scale, and company relevance.
- 60-79: useful signal. The item likely describes expansion or hiring, but may lack a large numeric count or strong source context.
- 35-59: weak signal. The item has some hiring language, but should be manually reviewed.
- Below 35: filtered out because the evidence is too weak or too noisy.

A score of 80 does not mean there is an 80 percent probability that the company is hiring. It means the article matched many deterministic rules that I consider strong evidence for a mass hiring or scale-up signal.

## Assumptions and Limitations

I assumed the evaluator wants a transparent rule-based system, not a black-box classifier. That is why the scoring logic is plain Python dictionaries, regexes, and explainable bonuses instead of a machine learning model.

The system can still produce false positives. For example, an article may mention a company, hiring, and a large number, but the number may refer to past hiring, industry-wide hiring, or a supplier network rather than direct company hiring. The noise penalties reduce some obvious mistakes such as layoff articles and hiring-freeze stories, but they do not solve every context problem.

The system can also miss true positives. Google News RSS may not index every press release, some company career pages are JavaScript-heavy, and some articles hide the strongest evidence behind paywalls or consent pages. If I had more time, I would add source-specific fetchers for company press-release pages, better date filtering, and a small evidence span extractor that quotes the exact sentence responsible for the score.

AI assistance was used to build the project structure, code, README, and tests. I verified the requirements against the supplied DOCX, kept the runtime detector free of AI API calls, ran the fixture output, compiled the Python files, and ran the unit tests. The AI usage note is stored in `ai-tool-usage-log/codex-session.md`.
