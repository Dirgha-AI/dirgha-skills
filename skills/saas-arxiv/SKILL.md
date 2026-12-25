---
name: saas-arxiv
description: Use when an agent needs to inspect or operate arXiv - confirm the query and rate limit, search papers through the API, read metadata and abstracts, download a PDF or source, and keep every action scoped, read-first and receipted.
license: Apache-2.0
---

# arXiv

arXiv is an open-access preprint server for physics, mathematics, computer science and related fields. The API at `http://export.arxiv.org/api/query` returns Atom XML; papers are at `https://arxiv.org/abs/<id>`, PDFs at `https://arxiv.org/pdf/<id>` and source at `https://arxiv.org/src/<id>`. The `arxiv` Python package wraps the API; there is no first-party CLI.

## When to use

- Confirm the query, identifier and rate limit before any call.
- Search papers by title, author, category or abstract and read metadata.
- Fetch a paper's abstract, authors, categories, DOI and version history.
- Download a PDF or source archive for a bounded analysis.
- Not for: bulk scraping, republishing copyrighted content, or submitting papers without a human owner.

## Preconditions

- No credentials by default; the API is public. Never print private keys, tokens or personal data from papers.
- Confirm the API and query first: `curl -s "http://export.arxiv.org/api/query?search_query=all:<term>&start=0&max_results=1"`.
- Least privilege: use read-only queries; respect the API's rate limit (one request every three seconds); cache results; never run bulk crawls against `arxiv.org`.
- CLI: no first-party arXiv CLI; use `curl` or the `arxiv` Python package (`pip install arxiv`). API: arXiv API (`http://export.arxiv.org/api/query`) and OAI-PMH (`http://export.arxiv.org/oai2`).

## Commands

### CLI

```bash
curl -s "http://export.arxiv.org/api/query?search_query=all:<term>&start=0&max_results=10&sortBy=submittedDate&sortOrder=descending" \
  | python3 -c 'import sys, xml.etree.ElementTree as ET; ns={"a":"http://www.w3.org/2005/Atom"}; root=ET.fromstring(sys.stdin.read()); [print(e.find("a:id",ns).text, e.find("a:title",ns).text.strip()) for e in root.findall("a:entry",ns)]'
curl -s "http://export.arxiv.org/api/query?id_list=<arxiv-id>" \
  | python3 -c 'import sys, xml.etree.ElementTree as ET; ns={"a":"http://www.w3.org/2005/Atom"}; root=ET.fromstring(sys.stdin.read()); e=root.find("a:entry",ns); print(e.find("a:title",ns).text.strip()); print(e.find("a:summary",ns).text.strip())'
curl -sL -o <paper.pdf> "https://arxiv.org/pdf/<arxiv-id>"
curl -sL -o <source.tar.gz> "https://arxiv.org/src/<arxiv-id>"
```

### API

```bash
# Python arxiv package: bounded search and metadata read; sleep between requests.
python3 -c '
import arxiv, time
client = arxiv.Client(page_size=10, delay_seconds=3)
search = arxiv.Search(query="<query>", max_results=10, sort_by=arxiv.SortCriterion.SubmittedDate)
for result in client.results(search):
    print(result.entry_id, result.title, result.published.date())
    time.sleep(3)
'
# OAI-PMH: harvest metadata for a bounded date window.
curl -s "http://export.arxiv.org/oai2?verb=ListRecords&metadataPrefix=arXiv&from=2026-01-01&until=2026-01-02" \
  | head -c 4000
# Read a paper's abstract page without scraping the full site.
curl -s "https://arxiv.org/abs/<arxiv-id>" | grep -o '<meta name="citation_title" content="[^"]*"'
```

## Safety rules

- Never print secrets or personal data: no private keys, tokens, reviewer names or author personal data in output or logs.
- Least privilege: use read-only queries; respect the API's rate limit (one request every three seconds); cache results; never run bulk crawls against `arxiv.org`.
- Read before write: read the paper metadata and license, then download or cite. Show the identifier, title, authors, license and intended use and get approval before redistributing content.
- Destructive calls (submit, withdraw or replace a paper, upload source) need explicit confirmation, a named target and a human owner.
- Bound every query and download with `max_results`, a date window and a timeout; never mirror a category or export full text into a conversation or an unapproved file.
- Treat papers and source as copyrighted research; verify the license before reuse and never republish full text or figures without permission.

## Dirgha here

Dirgha gates each arXiv request before it runs, records a signed receipt of the allowed or denied action, and scans queries and downloads for bulk crawling, rate-limit abuse and unlicensed republishing.
