"""Preview and check the static files in the repository root."""
import argparse
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path.cwd()


def public(path):
    return path.resolve().is_relative_to(ROOT) and not any(
        part.startswith((".", "_")) for part in path.relative_to(ROOT).parts
    )


class Preview(SimpleHTTPRequestHandler):
    def send_head(self):
        if not public(Path(self.translate_path(self.path))):
            self.send_error(404)
            return None
        return super().send_head()

    def list_directory(self, path):
        self.send_error(404)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id" and value:
                self.ids.add(value)
            if key in ("src", "href") and value:
                self.links.append((self.getpos()[0], value))


def check():
    errors = []
    if Path("CNAME").read_text().strip() != "www.nashel.org":
        errors.append("CNAME must contain www.nashel.org")
    pages = {}
    for path in ROOT.rglob("*.html"):
        if public(path):
            page = Page()
            page.feed(path.read_text(encoding="utf-8"))
            page.close()
            pages[path] = page
    if ROOT / "index.html" not in pages:
        errors.append("Missing index.html")
    for path, page in pages.items():
        source = path.relative_to(ROOT)
        for line, link in page.links:
            url = urlsplit(urljoin("/" + str(source), link))
            if url.scheme or url.netloc:
                continue
            target = ROOT / unquote(url.path).lstrip("/")
            if target.is_dir():
                target /= "index.html"
            if not public(target) or not target.is_file():
                errors.append(f"{source}:{line} missing local file {link}")
            elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                errors.append(f"{source}:{line} missing anchor {link}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked CNAME, homepage and local links in {len(pages)} HTML file(s).")


parser = argparse.ArgumentParser()
parser.add_argument("command", choices=["serve", "check"])
parser.add_argument("--port", type=int, default=8000)
args = parser.parse_args()
if args.command == "check":
    check()
else:
    with ThreadingHTTPServer(("127.0.0.1", args.port), Preview) as server:
        print(f"Preview at http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
