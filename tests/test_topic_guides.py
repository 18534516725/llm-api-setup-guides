"""Check the December tutorials as a collection without executing their examples."""
from pathlib import Path
import re
from urllib.parse import urlsplit
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "guides"


class TopicGuides(unittest.TestCase):
    def test_december_collection(self):
        catalog = (GUIDES / "教程总目录.md").read_text(encoding="utf-8")
        section = catalog.split("## 2026 年 12 月专题教程\n", 1)[1].split("\n## ", 1)[0]
        links = re.findall(r"\]\(([^)]+\.md)\)", section)
        self.assertEqual(len(links), 50)
        self.assertEqual(len(set(links)), 50)
        navigation = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        titles, descriptions = set(), set()
        for link in links:
            with self.subTest(link=link):
                self.assertEqual(navigation.count(": " + link + "\n"), 1)
                article = (GUIDES / link).read_text(encoding="utf-8")
                header, body = article.removeprefix("---\n").split("\n---\n", 1)
                meta = yaml.safe_load(header)
                self.assertTrue(meta["title"] and meta["description"] and meta["last_verified"])
                titles.add(meta["title"])
                descriptions.add(meta["description"])
                prose = re.sub(r"^ *```.*?^ *```[^\n]*", "", body, flags=re.M | re.S)
                self.assertEqual(len(re.findall(r"^# .+", prose, re.M)), 1)
                urls = re.findall(r"(?:\]\(|<)(https://[^)>\s]+)", prose)
                self.assertTrue(any(urlsplit(url).hostname for url in urls))
        self.assertEqual(len(titles), len(links))
        self.assertEqual(len(descriptions), len(links))


if __name__ == "__main__":
    unittest.main()
