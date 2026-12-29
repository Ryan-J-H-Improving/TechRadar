"""Discover author-provided examples in public READMEs. Never run project code."""
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from html.parser import HTMLParser
import re
import time
from urllib.parse import quote, urljoin, urlsplit, urlunsplit
import urllib.request


SOURCES = {
    "GitHub": ("github.com", "https://raw.githubusercontent.com/{}/HEAD/"),
    "HF Models": ("huggingface.co", "https://huggingface.co/{}/resolve/main/"),
}
SKIP = re.compile(r"shields\.io|badgen\.net|badge\.|/workflows/|star-history|trendshift|"
                  r"(?:^|[^a-z])(badges?|avatars?|icons?|logos?|favicon|banners?|sponsor|"
                  r"qr[-_ ]?code|cover|wechat)(?:[^a-z]|$)|二维码|徽章", re.I)
SHOW = re.compile(r"demo|showcase|walkthrough|screenshot|screen[-_ ]?record|preview|"
                  r"playground|quickstart|interface|演示|效果|截图|预览|体验", re.I)
LIVE = re.compile(r"\b(?:demo|playground|try (?:it|now|online)|live demo|interactive demo)\b|"
                  r"在线体验|演示|试用|试玩", re.I)
INLINE = {"raw.githubusercontent.com", "user-images.githubusercontent.com",
          "private-user-images.githubusercontent.com", "cdn-uploads.huggingface.co",
          "huggingface.co", "img.alicdn.com"}


def base_for(row):
    host, template = SOURCES[row["source"]]
    match = re.fullmatch(r"https://" + re.escape(host) + r"/([\w-]+/[\w.-]+)/?", row["url"], re.ASCII)
    if not match or match[1].split("/")[-1] in (".", ".."):
        raise ValueError("invalid project URL")
    return template.format(match[1])


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def read_document(base, tls):
    # Only fetch the two fixed document endpoints. Media and links are never crawled.
    url = (base.replace("/resolve/main/", "/raw/main/") if base.startswith("https://huggingface.co/") else base) + "README.md"
    client = urllib.request.build_opener(NoRedirect(), urllib.request.HTTPSHandler(context=tls))
    req = urllib.request.Request(url, headers={"User-Agent": "TechRadar/1.0"})
    with client.open(req, timeout=8) as response:
        return response.read(600_000).decode("utf-8", "replace")


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items = []
        self.anchor = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        label = a.get("alt") or a.get("title") or ""
        if tag == "a":
            self.anchor = [a.get("href"), label, "link"]
            self.items.append(self.anchor)
        elif tag in ("img", "video", "source"):
            if tag == "img" and re.fullmatch(r"\d{1,3}(?:px)?", a.get("width") or ""):
                if int(a["width"].removesuffix("px")) < 120:
                    return
            if self.anchor and label:
                self.anchor[1] = label
            self.items.append([a.get("src"), label, tag])

    def handle_data(self, data):
        if self.anchor and len(self.anchor[1]) < 150:
            self.anchor[1] += data[:150]

    def handle_endtag(self, tag):
        if tag == "a":
            self.anchor = None


def candidates(text):
    # Ignore example markup in fences and commented-out material.
    text = re.sub(r"(?ms)^[ \t]*(\x60{3,}|~{3,})[^\n]*\n.*?^[ \t]*\1[ \t\r]*$|<!--.*?-->", "", text)
    tags = Tags()
    tags.feed(text)
    yield from tags.items
    for m in re.finditer(r'(!?)\[([^\]\n]{0,500})\]\(\s*(<[^>\n]+>|[^\s)]+)', text):
        yield m[3].strip("<>"), m[2], "img" if m[1] else "link"
    for m in re.finditer(r'https://[^\s<>"\x27)\]]+', text):
        yield m[0].rstrip(".,;。"), "", "bare"


def normalize(base, raw):
    if not raw or raw.startswith(("#", "//")) or re.search(r'[\x00-\x1f\\<>"\x7f]', raw):
        return None
    try:
        u = urlsplit(urljoin(base, unescape(raw.strip())))
    except ValueError:
        return None
    host = u.hostname or ""
    if (u.scheme != "https" or u.netloc.lower() != host or len(u.geturl()) > 1500
            or not re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}", host)
            or host.startswith(("intranet", "localhost.")) or host.endswith((".local", ".internal", ".localhost", ".lan"))):
        return None
    path = quote(u.path, safe="/%:@+~!=$&*,-_")
    if host == "github.com" and re.match(r"^/[^/]+/[^/]+/(blob|raw)/", path):
        path = re.sub(r"^(/[^/]+/[^/]+)/(blob|raw)/", r"\1/", path)
        host = "raw.githubusercontent.com"
    if host == "huggingface.co":
        path = path.replace("/blob/", "/resolve/", 1)
    return urlsplit(urlunsplit(("https", host, path, u.query, u.fragment)))


def extract(text, base):
    found = {}
    for raw, label, tag in candidates(text):
        u = normalize(base, raw)
        if not u or SKIP.search(u.hostname + u.path + " " + label):
            continue
        path, host = u.path.lower(), u.hostname
        attachment = host == "github.com" and path.startswith("/user-attachments/assets/")
        if path.endswith((".mp4", ".webm", ".mov", ".m4v")) or tag == "video":
            kind, priority = "video", 5
        elif path.endswith(".gif"):
            kind, priority = "gif", 4
        elif path.endswith((".png", ".jpg", ".jpeg", ".webp", ".avif")) or (attachment and tag == "img"):
            kind, priority = "image", 2 if SHOW.search(path + " " + label) else 1
        elif attachment:
            if u.geturl() in found:
                continue
            kind, priority = "attachment", 4
        elif (host in {"youtube.com", "www.youtube.com", "youtu.be", "www.bilibili.com", "www.loom.com"}
              and path.startswith(("/watch", "/shorts/", "/embed/", "/video/", "/share/"))
              or host == "youtu.be" and len(path) > 1):
            kind, priority = "watch", 3
        elif (host == "huggingface.co" and path.startswith("/spaces/") or host.endswith(".hf.space")
              or tag == "link" and raw.startswith("https://") and LIVE.search(label)):
            kind, priority = "live", 3
        else:
            continue
        url = u.geturl()
        if url not in found or found[url][0] < priority:
            found[url] = (priority, dict(kind=kind, url=url, title=" ".join(label.split())[:100],
                                         inline=kind not in ("live", "watch") and (host in INLINE or attachment)))
    ordered = [entry for _, entry in sorted(found.values(), key=lambda x: -x[0])]
    # Lead with something that can play here. Reserve space for different formats.
    first = next((m for m in ordered if m["inline"]), None)
    if first:
        ordered.remove(first)
        ordered.insert(0, first)
    picks, extra, seen = [], [], set()
    for entry in ordered:
        (extra if entry["kind"] in seen else picks).append(entry)
        seen.add(entry["kind"])
    return (picks + extra)[:5]


def collect(rows, previous, tls, *, force=False):
    projects = [r for r in rows if r["source"] in SOURCES]
    old = {r["url"]: r.copy() for r in previous if r["source"] in SOURCES}
    now = int(time.time())
    pending = []
    for row in projects:
        last = old.get(row["url"], {})
        fresh = 0 <= now - last.get("demo_checked", 0) < 6 * 3600
        if not force and fresh and last.get("date") == row["date"]:
            row["demo_checked"] = last["demo_checked"]
            if last.get("demos"):
                row["demos"] = last["demos"]
        else:
            pending.append(row)

    def scan(row):
        try:
            base = base_for(row)
            return extract(read_document(base, tls), base)
        except Exception as exc:
            # A malformed third-party document must not block the daily digest.
            print("Demo lookup:", row["title"], type(exc).__name__)
            return None

    failures = cached = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        for row, media in zip(pending, pool.map(scan, pending)):
            row.pop("demos", None)
            row.pop("demos_cached", None)
            row.pop("demo_checked", None)
            if media is None:
                failures += 1
                media = old.get(row["url"], {}).get("demos")
                if media:
                    row["demos_cached"] = True
                    cached += 1
            else:
                row["demo_checked"] = now
            if media:
                row["demos"] = media
    return dict(projects=len(projects), matched=sum(bool(r.get("demos")) for r in projects),
                failed=failures, cached=cached, reused=len(projects)-len(pending))


def candidates_for_shelf(rows, daily, *, cached=False):
    """At most one project per owner. Never carry generated notes into discovery."""
    seen = {r["url"].rstrip("/").lower() for r in daily}
    owners, pool = set(), []
    for r in rows:
        if r["source"] != "GitHub" or (cached and not r.get("demos")):
            continue
        url = r["url"].rstrip("/").lower()
        owner = url.rsplit("/", 1)[0]
        if url in seen or owner in owners:
            continue
        owners.add(owner)
        item = {k:r[k] for k in ("url","source","title","desc","metric","date")}
        match = re.search(r"★\s*([\d,]+)",item["metric"])
        item.update(project=True, stars=int(match[1].replace(",","") or 0) if match else 0,
                    kind="GitHub 项目",action="先看作者演示，再核对 README 的运行条件与许可。")
        if cached:
            item.update(demos=r["demos"], demos_cached=True)
        pool.append(item)
        if len(pool) == 16:
            break
    return pool


def shelf(pool):
    def priority(r):
        media = r["demos"]
        kinds = {m["kind"] for m in media}
        return (any(m["inline"] for m in media), bool(kinds & {"video","gif","attachment"}),
                "live" in kinds, len(kinds), r["stars"])
    return sorted((r for r in pool if r.get("demos")), key=priority, reverse=True)[:6]
