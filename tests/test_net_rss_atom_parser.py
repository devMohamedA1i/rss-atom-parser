import json

from net_rss_atom_parser import parse_feed
from net_rss_atom_parser.cli import main

RSS = """<?xml version="1.0"?>
<rss version="2.0"><channel>
<title>Example News</title><link>https://example.com</link>
<item><title>Second</title><link>https://example.com/2</link>
<guid>g2</guid><pubDate>Mon, 05 Jan 2026 10:00:00 GMT</pubDate>
<description>Second story</description>
<enclosure url="https://example.com/a.mp3" type="audio/mpeg"/></item>
<item><title>First</title><link>https://example.com/1</link>
<pubDate>Sun, 04 Jan 2026 10:00:00 GMT</pubDate></item>
</channel></rss>"""

ATOM = """<?xml version="1.0"?>
<feed xmlns="http://www.w3.org/2005/Atom">
<title>Atom Blog</title>
<entry><id>urn:1</id><title>Post One</title>
<link rel="alternate" href="https://blog.example.com/1"/>
<published>2026-01-03T09:00:00Z</published><summary>Hi</summary></entry>
</feed>"""


def test_rss_normalized_and_sorted():
    report = parse_feed(RSS)
    assert report["kind"] == "rss"
    assert report["entries"][0]["title"] == "Second"
    assert report["entries"][0]["published"].startswith("2026-01-05")
    assert report["entries"][0]["enclosures"][0]["type"] == "audio/mpeg"


def test_atom():
    report = parse_feed(ATOM)
    assert report["kind"] == "atom"
    assert report["entries"][0]["link"] == "https://blog.example.com/1"
    assert report["entries"][0]["summary"] == "Hi"


def test_cli(tmp_path, capsys):
    feed = tmp_path / "feed.xml"
    feed.write_text(RSS)
    assert main([str(feed), "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["entries"][0]["title"] == "Second"
