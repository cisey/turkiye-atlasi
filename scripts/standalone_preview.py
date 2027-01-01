"""Create a self-contained synthetic discovery HTML for mobile inspection."""
import argparse
import base64
import json
from pathlib import Path
import re
import tempfile
from scripts.preview_package import ROOT, build

def standalone(output, *, identity_v2=False):
    output=Path(output)
    if output.name!=("kimlik-demo.html" if identity_v2 else "kesfet-demo.html"):
        raise ValueError("standalone_filename")
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)/("identity-preview-data" if identity_v2 else "preview-data")
        build(root, identity_v2=identity_v2)
        data={p.relative_to(root).as_posix():p.read_text(encoding="utf-8")
              for p in root.rglob("*.json")}
    # Preserve exact payload text while preventing script closing tags.
    embedded=json.dumps(data,ensure_ascii=True).replace("<","\\u003c")
    html=(ROOT/"kesfet.html").read_text(encoding="utf-8")
    icon="data:image/png;base64,"+base64.b64encode((ROOT/"atlas-icon-192.png").read_bytes()).decode("ascii")
    html=html.replace("./atlas-icon-192.png",icon)
    if identity_v2:
        html=html.replace('<html lang="tr">','<html lang="tr" data-identity-version="2">',1)
    css=(ROOT/"css/ortak.css").read_text(encoding="utf-8")
    theme=(ROOT/"js/tema.js").read_text(encoding="utf-8")
    script=(ROOT/"js/kesfet.js").read_text(encoding="utf-8")
    favorites=(ROOT/"js/favoriler.js").read_text(encoding="utf-8")
    favorite_page=(ROOT/"favoriler.html").read_text(encoding="utf-8")
    journey=(ROOT/"js/yolculuk.js").read_text(encoding="utf-8")
    route_contract=(ROOT/"js/rota-sozlesmesi.js").read_text(encoding="utf-8")
    demo_road=(ROOT/"js/ornek-yol-agi.js").read_text(encoding="utf-8")
    journey_page=(ROOT/"yolculuk.html").read_text(encoding="utf-8")
    trip=re.search(r'<section id="journey-panel".*?</section>',journey_page,re.S).group(0)
    panel=re.search(r'<section id="favorites-panel".*?</section>',favorite_page,re.S).group(0)
    html=html.replace('<link rel="stylesheet" href="./css/ortak.css">',"<style>"+css+"</style>")
    html=html.replace('<script defer src="./js/tema.js"></script>','').replace('<script defer src="./js/kesfet.js"></script>','').replace('<script defer src="./js/favoriler.js"></script>','')
    html=html.replace('<script defer src="./js/scale-reader.js"></script>','')
    html=html.replace('<script defer src="./js/atlas-reader.js"></script>','').replace('<script defer src="./js/atlas-app.js"></script>','')
    html=re.sub(r'<nav\b[^>]*>.*?</nav>','',html,flags=re.S)
    html=html.replace('href="./index.html"','href="#"').replace('href="./favoriler.html"','href="#favorites-panel"')
    html=html.replace('</main>',panel+trip+'</main>')
    html=html.replace('</body>','<script>globalThis.ATLAS_PREVIEW_BYTES='+embedded+';</script><script>'+theme+'</script><script>'+favorites+'</script><script>'+script+'</script><script>'+route_contract+'</script><script>'+demo_road+'</script><script>'+journey+'</script></body>')
    output.write_text(html,encoding="utf-8")
    return output
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--identity-v2", action="store_true")
    a=p.parse_args()
    standalone(a.output, identity_v2=a.identity_v2)
if __name__=="__main__":
    main()
