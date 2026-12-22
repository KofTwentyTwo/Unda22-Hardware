"""Check the static site from the build context or against a running deployment."""

import argparse
import hashlib
import http.client
import logging
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from packages import packages, verify

SITE = Path(__file__).resolve().parents[2] / "website"
MEDIA = ("assets/flow.mp4", "assets/hardware.mp4", "assets/rear-dock.mp4", "assets/blue-hour.mp3", "downloads/blue-hour-24bit.flac")
EXPECTED_ARCHIVES = 6
OK = 200
PARTIAL = 206
MISSING = 404
LOG = logging.getLogger(__name__)


class Index(HTMLParser):
   """Capture relative file links and distinct fragment IDs."""

   def __init__(self) -> None:
      """Include media loaded outside the initial HTML document."""
      super().__init__()
      self.ids = set()
      self.fragments = set()
      self.local = set(MEDIA)

   def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
      """Check markup and its local targets without fetching remote links."""
      for name, value in attrs:
         if not value:
            continue
         if name == "id":
            if value in self.ids:
               raise ValueError(f"Duplicate ID {value}")
            self.ids.add(value)
         if name in ("src", "href", "poster"):
            url = urlsplit(value)
            if url.scheme or url.netloc:
               continue
            if url.path:
               self.local.add(unquote(url.path))
            elif url.fragment:
               self.fragments.add(url.fragment)


def inventory() -> list[str]:
   """Require complete downloads, scripts, assets, and valid fragment targets."""
   for target, digest, _ in packages():
      verify(target, digest)
   local = set()
   for page in ("index.html", "flow.html", "download.html", "hardware.html", "privacy.html", "support.html"):
      doc = Index()
      doc.feed((SITE / page).read_text(encoding="utf-8"))
      doc.close()
      if doc.fragments - doc.ids:
         raise ValueError(f"Unknown anchor in {page}: {doc.fragments - doc.ids}")
      if page in {"index.html", "download.html"} and "flow.html" not in doc.local:
         raise ValueError(f"Missing listening room link in {page}")
      if page == "flow.html":
         if not {"work", "groove", "pulse", "claims", "next"} <= doc.fragments:
            raise ValueError("Missing listening room chapter link")
         if not {"flow.js", "player.js", "flow.css", "download.html"} <= doc.local:
            raise ValueError("Incomplete listening room")
      local.update(doc.local)
   if len(list((SITE / "downloads").glob("*.zip"))) != EXPECTED_ARCHIVES:
      raise ValueError("Run tools/build_downloads.py before checking the site")
   for name in local:
      asset = SITE / name
      if not asset.resolve().is_relative_to(SITE) or not asset.is_file() or asset.stat().st_size == 0:
         raise ValueError(f"Missing or unsafe asset {name}")
   return sorted(p.relative_to(SITE).as_posix() for p in SITE.rglob("*") if p.is_file() and p.name != "README.md")


def online(origin: str, files: list[str]) -> None:
   """Compare deployed content and exercise seeking, missing files and hardening."""
   url = urlsplit(origin)
   if url.scheme not in ("https", "http") or not url.hostname or url.path not in ("", "/") or url.username or url.query or url.fragment:
      raise ValueError("Provide one site origin")
   client = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
   conn = client(url.hostname, url.port, timeout=45)
   try:
      for path in files:
         data = (SITE / path).read_bytes()
         route = {"index.html": "/", "flow.html": "/flow", "hardware.html": "/hardware", "download.html": "/download",
                  "privacy.html": "/privacy", "support.html": "/support"}
         conn.request("GET", route.get(path, "/" + path))
         response = conn.getresponse()
         if response.status != OK or hashlib.sha256(response.read()).digest() != hashlib.sha256(data).digest():
            raise ValueError(f"Wrong content or status for {path}")
         if not response.getheader("Content-Security-Policy") or response.getheader("X-Content-Type-Options") != "nosniff":
            raise ValueError(f"Missing headers for {path}")
         if path in MEDIA:
            conn.request("GET", "/" + path, headers={"Range": "bytes=1024-2047"})
            part = conn.getresponse()
            if part.status != PARTIAL or part.getheader("Content-Range") != f"bytes 1024-2047/{len(data)}" or part.read() != data[1024:2048]:
               raise ValueError(f"Range request failed for {path}")
      for path in ("/.git/config", "/tools/build_downloads.py", "/not-found", "/README.md"):
         conn.request("GET", path)
         response = conn.getresponse()
         response.read()
         if response.status != MISSING:
            raise ValueError(f"Unexpected file {path}")
   finally:
      conn.close()


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO)
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--origin")
   args = parser.parse_args()
   paths = inventory()
   if args.origin:
      online(args.origin, paths)
   LOG.info("Verified %d site files in %s", len(paths), args.origin or SITE)
