"""Run after the strict build, using only the Python standard library."""
import argparse
import gzip
from html.parser import HTMLParser
from pathlib import Path
import json
import re
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.descriptions = []
        self.social = {}
        self.headings = 0
        self.blocks = []
        self.script = None
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1":
            self.headings += 1
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs["href"])
        if tag == "meta" and attrs.get("name") == "description":
            self.descriptions.append(attrs["content"].strip())
        key = attrs.get("property") or attrs.get("name")
        if tag == "meta" and key in {"og:description", "twitter:description"}:
            self.social[key] = attrs["content"]
        if tag == "meta" and attrs.get("name") == "robots":
            self.noindex |= "noindex" in attrs["content"].lower()
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.script = []

    def handle_data(self, data):
        if self.script is not None:
            self.script.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.script is not None:
            self.blocks.append(json.loads("".join(self.script)))
            self.script = None


def verify(root, history=None):
    xml = (root / "sitemap.xml").read_bytes()
    assert gzip.decompress((root / "sitemap.xml.gz").read_bytes()) == xml
    tree = ElementTree.fromstring(xml)
    seen = set()
    descriptions = set()
    articles = 0
    for node in tree.findall("{*}url"):
        url = node.findtext("{*}loc")
        modified = node.findtext("{*}lastmod")
        assert url.startswith("https://docs.nexotoken.net/") and url not in seen, url
        seen.add(url)
        path = unquote(urlsplit(url).path).strip("/")
        page = Metadata()
        page.feed((root / path / "index.html").read_text(encoding="utf-8"))
        assert page.canonicals == [url] and page.headings == 1 and not page.noindex, url
        assert len(page.descriptions) == 1, url
        description = page.descriptions[0]
        assert description and description not in descriptions, url
        assert page.social == {"og:description": description, "twitter:description": description}, url
        descriptions.add(description)
        if history == "full":
            assert modified, f"Missing Git modification date for {url}"
        if history == "shallow":
            assert modified is None, f"Unverified modification date for {url}"
        if modified:
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", modified), url
        # README.md inside a guide directory renders at the directory root.
        if "/" in path or (path and (Path("guides") / path).is_dir()):
            assert len(page.blocks) == 1, url
            article = page.blocks[0]
            assert article["@type"] == "TechArticle" and article["headline"], url
            assert article["url"] == article["mainEntityOfPage"] == url, url
            assert article["description"] == description, url
            assert article.get("dateModified") == modified, url
            articles += 1
    assert len(seen) == len(list(root.rglob("index.html"))), "Missing sitemap entry"
    assert articles == len(list(Path("guides").glob("*/*.md"))), "Missing article metadata"
    assert not (root / "overrides").exists(), "Do not serve template files"
    print(f"Verified {len(seen)} canonical pages and {articles} articles")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--history", choices=("full", "shallow"))
    args = parser.parse_args()
    verify(args.root, args.history)
