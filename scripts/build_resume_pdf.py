"""Build individual and combined PDFs from Jekyll's post-write hook."""

import argparse
import re
import subprocess
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import NamedTuple
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
CHROMIUM_DATE = re.compile(rb"^/(CreationDate|ModDate) \(D:\d{14}\+00'00'\)", re.MULTILINE)


class PdfCopies(NamedTuple):
    download: bytes
    shared: bytes


def check_download(page, selector, href):
    button = page.locator(selector)
    if button.count() != 1 or button.get_attribute("href") != href:
        raise RuntimeError(f"Expected a download link to {href} on {page.url}")
    if button.is_visible():
        raise RuntimeError(f"Print styles did not hide the download link on {page.url}")


def print_resume(page):
    if not page.locator("main h3").first.is_visible():
        raise RuntimeError("Missing resume content")
    return page.pdf(
        format="A4", print_background=True, tagged=True, outline=True,
        margin={"top": "12mm", "bottom": "16mm", "left": "14mm", "right": "14mm"},
        display_header_footer=True, header_template="<span></span>",
        footer_template="""
          <div style="width:100%;margin:0 14mm;display:flex;justify-content:space-between;
                      color:#607080;font:9px sans-serif;border-top:1px solid #d4dce2;padding-top:5px">
            <span class="title"></span>
            <span><span class="pageNumber"></span> / <span class="totalPages"></span></span>
          </div>""",
    )


def print_portfolio(page):
    # The cover and each case have their own A4 layout and footer.
    sheets = page.locator("main .sheet")
    if sheets.count() < 2 or sheets.count() != page.locator(".index a").count() + 1:
        raise RuntimeError("Portfolio contents and case count do not match")
    overflow = sheets.evaluate_all("""pages => pages
        .filter(sheet => sheet.scrollHeight > sheet.clientHeight + 1)
        .map(sheet => sheet.id)""")
    if overflow:
        raise RuntimeError(f"Portfolio content exceeds A4 on: {', '.join(overflow)}")
    missing = page.locator("main .sheet h2:empty, main .sheet .outcome p:empty, .index b:empty")
    if missing.count():
        raise RuntimeError(f"Missing translated case content on {page.url}")
    return page.pdf(
        format="A4", prefer_css_page_size=True, print_background=True, tagged=True, outline=True,
    )


def print_versions(page, print_pdf, selector, target_path, public_url):
    """Render the download and the shareable copy with their respective web links."""
    link = page.locator(selector)
    if link.count() != 1 or not link.is_visible():
        raise RuntimeError(f"Missing visible print link {selector} on {page.url}")
    href = link.get_attribute("href") or ""
    target = urlsplit(href)
    if target.scheme not in ("http", "https") or not target.hostname or target.path != target_path:
        raise RuntimeError(f"Invalid print link on {page.url}: {href}")

    shared_href = public_url.rstrip("/") + target_path if public_url else href
    shared_target = urlsplit(shared_href)
    if (shared_target.scheme not in ("http", "https") or shared_target.path != target_path
            or shared_target.hostname in (None, "localhost", "127.0.0.1", "::1", "resume.test")):
        raise RuntimeError(f"Expected a public URL for {target_path}, got {shared_href}")

    # Relative case links must follow the cover link, never the renderer's test host.
    cases = page.locator('a[href*="portfolio/#case-"]')
    if cases.evaluate_all("(links, path) => links.some(a => a.pathname !== path)", target_path):
        raise RuntimeError(f"Case link targets another language on {page.url}")

    def render_copy(base_url):
        link.evaluate("(a, href) => a.href = href", base_url)
        cases.evaluate_all("(links, base) => links.forEach(a => a.href = base + a.hash)", base_url)
        return print_pdf(page)

    download = render_copy(href)
    shared = download
    if shared_href != href:
        shared = render_copy(shared_href)
    return PdfCopies(download, shared), shared_href


def link_section(source, href, destination, cases=None):
    """Keep the cover and case links clickable without a network connection."""
    from pypdf.generic import ArrayObject, NameObject

    found = False
    for ref in source.get("/Annots", []):
        link = ref.get_object()
        if "/A" not in link:
            continue
        uri = link["/A"].get("/URI", "")
        if uri == href:
            target = ArrayObject([destination.indirect_reference, NameObject("/Fit")])
            found = True
        elif cases is not None and uri.startswith(href + "#case-"):
            key = "/" + urlsplit(uri).fragment
            if key not in cases:
                raise RuntimeError(f"Missing portfolio case for {uri}")
            target = cases[key].dest_array
        else:
            continue
        del link["/A"]
        link[NameObject("/Dest")] = target
    return found


def combine(resume, portfolio, resume_url, portfolio_url, author, lang):
    # Only the interpreter selected by the Jekyll hook needs the merger.
    from pypdf import PdfReader, PdfWriter

    english = lang == "en"
    title = "CV and Portfolio" if english else "이력서 및 포트폴리오"
    writer = PdfWriter()
    writer.append(PdfReader(BytesIO(resume)), outline_item="CV" if english else "이력서")
    cover = len(writer.pages)
    writer.append(PdfReader(BytesIO(portfolio)), outline_item="Portfolio" if english else "포트폴리오")
    cases = writer.named_destinations
    for i in range(cover):
        found = link_section(writer.pages[i], portfolio_url, writer.pages[cover], cases)
        if i == 0 and not found:
            raise RuntimeError(f"Missing PDF link to {portfolio_url}")
    if not link_section(writer.pages[cover], resume_url, writer.pages[0]):
        raise RuntimeError(f"Missing PDF link to {resume_url}")
    writer.add_metadata({"/Title": f"{author} | {title}", "/Author": author})
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def render(site, baseurl, public_url):
    baseurl = baseurl.strip("/")
    prefix = f"/{baseurl}/" if baseurl else "/"

    # Mount the built files at Jekyll's base URL without starting an HTTP server.
    def local_asset(route):
        path = unquote(urlsplit(route.request.url).path)
        if not path.startswith(prefix):
            return route.abort()
        asset = (site / path[len(prefix):]).resolve()
        if asset.is_dir():
            asset = (asset / "index.html").resolve()
        if site in asset.parents and asset.is_file():
            route.fulfill(path=asset)
        else:
            route.abort()

    def open_page(page, path, lang, output, combined, kind):
        page.goto("https://resume.test" + path)
        page.evaluate("document.fonts.ready")
        if page.locator("html").get_attribute("lang").split("-")[0] != lang:
            raise RuntimeError(f"Unexpected language on {page.url}")
        for code, folder in (("ko", ""), ("en", "en/")):
            href = prefix + folder + ("portfolio/" if kind == "portfolio" else "")
            if page.locator(f'.language-switch a[hreflang="{code}"][href="{href}"]').count() != 1:
                raise RuntimeError(f"Missing language option {code} on {page.url}")
        check_download(page, f"a.{kind}-download", prefix + output.as_posix())
        check_download(page, "a.combined-download", prefix + combined.as_posix())

    outputs = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(locale="ko-KR", color_scheme="light")
        page.route("https://resume.test/**", local_asset)
        page.emulate_media(media="print")
        for lang, folder, suffix in (("ko", "", ""), ("en", "en/", "-en")):
            home = prefix + folder
            projects = home + "portfolio/"
            cv_pdf = Path(f"output/pdf/minsang-kim-resume{suffix}.pdf")
            portfolio_pdf = Path(f"output/pdf/minsang-kim-portfolio{suffix}.pdf")
            combined_pdf = Path(f"output/pdf/minsang-kim-combined{suffix}.pdf")

            open_page(page, home, lang, cv_pdf, combined_pdf, "resume")
            author = page.locator(".header-left h1").inner_text().strip()
            if page.locator(f'a.portfolio-link[href="{projects}"]').count() != 1:
                raise RuntimeError(f"Missing link from resume to portfolio on {page.url}")
            resume, portfolio_url = print_versions(page, print_resume, "a.portfolio-print", projects, public_url)

            open_page(page, projects, lang, portfolio_pdf, combined_pdf, "portfolio")
            if page.locator(f'a.logo[href="{home}"]').count() != 1:
                raise RuntimeError(f"Missing link from portfolio to resume on {page.url}")
            portfolio, resume_url = print_versions(page, print_portfolio, "a.resume-print", home, public_url)
            combined = combine(resume.shared, portfolio.shared, resume_url, portfolio_url, author, lang)
            outputs[cv_pdf] = resume
            outputs[portfolio_pdf] = portfolio
            outputs[combined_pdf] = PdfCopies(combined, combined)
        browser.close()
    return outputs


def comparison_key(data):
    # Chromium varies timestamps and the starting ID of tagged table headers.
    # Compare references by first occurrence without changing the PDF itself.
    ids = {}

    def node_id(match):
        return b"(node%d)" % ids.setdefault(match[0], len(ids))

    return re.sub(rb"\(node\d{8}\)", node_id, CHROMIUM_DATE.sub(rb"/\1", data))


def publish_shared(path, data):
    """Keep the tracked file when only Chromium's generated metadata changed."""
    if path.is_file():
        previous = path.read_bytes()
        if previous == data or (len(previous) == len(data) and comparison_key(previous) == comparison_key(data)):
            return previous
    publish(path, data)
    return data


def publish(path, data):
    # Readers must get either the last good PDF or the complete new one.
    path.parent.mkdir(parents=True, exist_ok=True)
    f = NamedTemporaryFile(dir=path.parent, prefix=".resume-", delete=False)
    tmp = Path(f.name)
    try:
        with f:
            f.write(data)
        tmp.chmod(0o644)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, help="Completed Jekyll destination")
    parser.add_argument("--baseurl", default="")
    parser.add_argument("--public-url", help="Public site origin when running Jekyll serve")
    args = parser.parse_args()
    if args.site is None:
        # Preserve the old manual command. Only Jekyll initiates rendering.
        subprocess.run(["bundle", "exec", "jekyll", "build"], cwd=ROOT, check=True)
        return

    site = args.site.resolve()
    # Finish rendering and merging before replacing any existing downloads.
    for pdf, copies in render(site, args.baseurl, args.public_url).items():
        shared = publish_shared(ROOT / pdf, copies.shared)
        publish(site / pdf, shared if copies.download == copies.shared else copies.download)


if __name__ == "__main__":
    main()
