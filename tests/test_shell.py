import unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
ROOT = Path(__file__).resolve().parents[1]
class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.active = 0
        self.active_links = []
        self.ids = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.active += int(a.get('aria-current') == 'page')
        if a.get('aria-current') == 'page':
            self.active_links.append(a.get('href'))
        if 'id' in a:
            self.ids.append(a['id'])
        self.links.extend(a[k] for k in ('href', 'src') if k in a)
class ShellTests(unittest.TestCase):
    def test_pages(self):
        for name in ('index.html','kesfet.html','yolculuk.html','favoriler.html'):
            html = (ROOT / name).read_text(encoding='utf-8')
            p = Parser()
            p.feed(html)
            self.assertIn('lang="tr"', html)
            self.assertIn('viewport', html)
            self.assertEqual(p.active, 1)
            self.assertEqual(p.active_links, ['./' + name])
            self.assertEqual(len(p.ids), len(set(p.ids)))
            self.assertIn('tema', p.ids)
            self.assertIn('GELİŞTİRME ÖNİZLEMESİ', html)
            self.assertIn('aria-label="Ana menü"', html)
            for target in ('index.html','kesfet.html','yolculuk.html','favoriler.html'):
                self.assertIn('./' + target, p.links)
            for link in p.links:
                url = urlsplit(link)
                self.assertFalse(url.scheme or url.netloc)
                self.assertTrue(url.path.startswith('./'))
                self.assertTrue((ROOT / url.path).is_file(), link)
if __name__ == '__main__':
    unittest.main()
