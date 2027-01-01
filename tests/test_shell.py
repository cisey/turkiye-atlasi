import unittest
import base64
import hashlib
import json
import struct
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
    def test_live_entry(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn('url=./yerel-atlas.html', html)
        self.assertIn('href="./yerel-atlas.html"', html)
        app = (ROOT / 'yerel-atlas.html').read_text(encoding='utf-8')
        p = Parser()
        p.feed(app)
        self.assertEqual(len(p.ids), len(set(p.ids)))
        for element in ('app','jump-explore','jump-route','jump-favorites',
                        'theme-toggle','route-tools','trip-stops','app-update'):
            self.assertIn(element, p.ids)
        for path in ('manifest.webmanifest','atlas-sw.js','vendor/leaflet.js',
                     'vendor/leaflet.css','atlas-icon.svg'):
            self.assertTrue((ROOT / path).is_file(), path)
    def test_radar_identity(self):
        expected = {192: "d188a8ba26c474b7e6e733dba2741a2336adfc0d3f7ca3845c7bd1a1b618d377",
                    512: "65c621b6faaf7602a6327565bef77c22e98215d54966fa5f14216b5e9cd034d1"}
        manifest = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["icons"], [
            {"src": f"./atlas-icon-{size}.png", "sizes": f"{size}x{size}", "type": "image/png", "purpose": "any maskable"}
            for size in expected
        ])
        for size, digest in expected.items():
            icon = (ROOT / f"atlas-icon-{size}.png").read_bytes()
            self.assertEqual(hashlib.sha256(icon).hexdigest(), digest)
            self.assertEqual(struct.unpack(">II", icon[16:24]), (size, size))
            self.assertIn(f"atlas-icon-{size}.png", (ROOT / "atlas-sw.js").read_text(encoding="utf-8"))
        legacy = (ROOT / "atlas-icon.svg").read_text(encoding="utf-8")
        self.assertEqual(base64.b64decode(legacy.split("data:image/png;base64,")[1].split('"')[0]),
                         (ROOT / "atlas-icon-512.png").read_bytes())
        for name in ("index.html", "yerel-atlas.html", "kesfet.html", "yolculuk.html", "favoriler.html"):
            html = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn('rel="icon" href="./atlas-icon-192.png"', html)
            self.assertIn('rel="apple-touch-icon" href="./atlas-icon-192.png"', html)
        for name in ("kesfet.html", "yolculuk.html", "favoriler.html"):
            self.assertIn('class="ico" src="./atlas-icon-192.png"', (ROOT / name).read_text(encoding="utf-8"))
    def test_pages(self):
        for name in ('kesfet.html','yolculuk.html','favoriler.html'):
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
