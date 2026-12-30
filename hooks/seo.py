"""Supply page metadata without touching the source files of daily articles."""
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess

from markupsafe import escape

_dates = {}


def revision_dates(docs_dir):
    """One history scan, independent of checkout timestamps and build dates."""
    try:
        def git(*args):
            return subprocess.check_output(
                ["git", "-C", str(docs_dir), *args], text=True,
                encoding="utf-8", stderr=subprocess.DEVNULL,
            )
        if git("rev-parse", "--is-shallow-repository").strip() != "false":
            return {}
        history = git("-c", "core.quotepath=false", "log", "--no-renames",
                      "--format=@%cs", "--name-only", "--relative", "--", ".")
    except (OSError, subprocess.CalledProcessError):
        return {}
    dates = {}
    date = None
    for value in history.splitlines():
        if re.fullmatch(r"@\d{4}-\d{2}-\d{2}", value):
            date = value[1:]
        elif date and value.endswith(".md"):
            dates.setdefault(value, date)
    return dates


def on_config(config):
    global _dates
    _dates = revision_dates(Path(config["docs_dir"]))
    return config


class Outline(HTMLParser):
    def __init__(self):
        super().__init__()
        self.headings = []
        self.tag = None
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("h1", "h2"):
            self.tag = tag
            self.parts = []

    def handle_data(self, data):
        if self.tag:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if self.tag == tag:
            text = " ".join("".join(self.parts).strip("¶ \n").split())
            text = re.sub(r"^\d+[.、)]\s*", "", text)
            if text and text not in self.headings:
                self.headings.append(text)
            self.tag = None


def description(html, title):
    outline = Outline()
    outline.feed(html)
    primary = outline.headings[0] if outline.headings else title
    details = [h for h in outline.headings[1:] if h not in
               {"目录", "官方来源", "参考资料", "相关教程", "参考链接", "FAQ", "延伸阅读"}]
    if not details:
        return primary
    return primary.rstrip("。！？") + "。文中涵盖" + "、".join(details[:4]) + "。"


def on_page_content(html, page, **kwargs):
    uri = page.file.src_uri
    # MkDocs 1.6 uses the greatest update_date to timestamp sitemap.xml.gz.
    # It must stay an ISO date even for a shallow checkout or an untracked draft.
    # Only a known Git date may be used as a public modification date.
    modified = _dates.get(uri)
    page.meta["git_modified"] = modified
    if modified:
        page.update_date = modified
    if not page.meta.get("description"):
        page.meta["description"] = description(html, page.title)
    if "/" in uri and uri.endswith(".md"):
        article = {
            "@context": "https://schema.org",
            "@type": "TechArticle",
            "headline": page.title,
            "description": page.meta["description"],
            "url": page.canonical_url,
            "mainEntityOfPage": page.canonical_url,
            "inLanguage": "zh-CN",
            "publisher": {"@type": "Organization", "name": "NexoToken",
                          "url": "https://www.nexotoken.net/"},
        }
        if modified:
            article["dateModified"] = modified
        page.meta["tech_article"] = article
    # Material renders the description directly inside a quoted HTML attribute.
    # Escape only after constructing JSON-LD, which needs the original text.
    page.meta["description"] = escape(page.meta["description"])
    return html
