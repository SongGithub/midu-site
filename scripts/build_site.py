"""Package only public website files; never publish the repository root."""

from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import shutil


class Stylesheets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "link" and attributes.get("rel") == "stylesheet":
            self.links.append(attributes["href"].split("?")[0])


root = Path(__file__).resolve().parents[1]
ui = root / "assets" / "midu-ui"
stylesheets = ("midu.css", "tokens.css")
if not all((ui / name).is_file() for name in stylesheets):
    raise SystemExit("Missing Midu UI. Run git submodule update --init assets/midu-ui.")
output = root / "dist"
if output.is_symlink():
    raise SystemExit("Refusing to replace a symlink at dist.")
if output.exists():
    shutil.rmtree(output)
output.mkdir()
for name in ("index.html", "CNAME", ".nojekyll"):
    shutil.copyfile(root / name, output / name)
shutil.copytree(root / "assets", output / "assets", ignore=shutil.ignore_patterns("midu-ui"))
# Publish the runtime CSS only, excluding submodule metadata and documentation.
public_ui = output / "assets" / "midu-ui"
public_ui.mkdir()
for name in stylesheets:
    shutil.copyfile(ui / name, public_ui / name)
shutil.copytree(root / "work", output / "work")
(output / "products").mkdir()
shutil.copytree(root / "products" / "memory-bridge", output / "products" / "memory-bridge")
for page in output.rglob("*.html"):
    styles = Stylesheets()
    html = page.read_text(encoding="utf-8")
    styles.feed(html)
    if not styles.links or (page.parent / styles.links[0]).resolve() != public_ui / "midu.css":
        raise SystemExit(f"{page.relative_to(output)} must load Midu UI first.")
    # A fresh page must not reuse an older cached version of its layout.
    for href in styles.links:
        version = sha256((page.parent / href).read_bytes()).hexdigest()[:12]
        html = html.replace(f'href="{href}"', f'href="{href}?v={version}"')
    page.write_text(html, encoding="utf-8")
print("Website packaged in dist/: HTML, CNAME, .nojekyll, assets, work pages and Memory Bridge.")
