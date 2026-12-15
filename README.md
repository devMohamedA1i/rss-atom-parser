# net-rss-atom-parser

Fault-tolerant RSS 2.0 and Atom feed parser normalizing entries, dates (RFC-822 and ISO), GUIDs, and enclosures. A Python package for networking, protocols, proxies, and parsers that runs locally, with a test suite designed to pass completely offline.

## Problem

Feeds in the wild have mixed date formats and broken items. This parser normalizes both dialects into one entry shape, sorts by publication time, and counts skipped malformed items instead of dying.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Parse a feed file:

```bash
net-rss-atom-parser feed.xml --format json
```

3. Or stdin with a limit:

```bash
cat feed.xml | net-rss-atom-parser --limit 5
```

## Architecture

RSS items read title/link/guid/pubDate/description/enclosure; Atom entries resolve alternate links, enclosure links, and published/updated timestamps. Dates parse via `parsedate_to_datetime` then ISO fallbacks, normalized to UTC ISO strings.

## Usage

```python
from net_rss_atom_parser import parse_feed

feed = parse_feed(xml_text)
print(feed["entries"][0]["title"])
```

CLI flags: positional `feed` (or `-`), `--limit`, and `--format {text,json}`.

## License

Apache-2.0. See [LICENSE](LICENSE).
