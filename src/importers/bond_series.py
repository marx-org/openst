"""Savings-bond series importer (D79 19.4) — obligacjeskarbowe.pl -> openst.bond_series.

Data source: ``https://www.obligacjeskarbowe.pl/oferta``

The Ministry of Finance publishes the *currently active* emission of each of the
eight retail savings-bond series (OTS, ROR, DOR, TOS, COI, ROS, EDO, ROD). Each
series page (``/oferta/{slug}``) carries a two-column product-details table
(label cell + value cell rows: Seria, Oprocentowanie, Sprzedaż, Cena sprzedaży,
…) plus the redemption-fee schedule in the "Zamiana" prose. The series pages
*always* render the currently-active emission, so a run accumulates at most one
emission per series; new monthly emissions are picked up over time.

**2026-12 site rebuild (openst#37).** Between 2026-12-03 and 2026-12-04 the
site was rebuilt (Next.js): the old ``/oferta-obligacji/`` aggregate page and
the per-emission pages ``/oferta-obligacji/{slug}/{symbol}/`` are gone (their
308 redirects land on 404), the details moved from a
``<strong class="product-details__list-label">``/``<span …-value">`` list to
the table above, and the static ``<option>`` catalogue on ``/listy-emisyjne/``
is now JS-rendered. The importer follows the new structure:

  * the aggregate page is ``/oferta`` and links the eight series pages;
  * historical emissions are enumerated from the site's own JSON API
    ``/api/modules/treasury-bond-table-filter-options?archive=false|true``
    (the same endpoint the JS page calls), which lists every emission per
    series — but publishes **no** rate/margin/fee data for them (only a link
    to the emission's list-emisyjny PDF);
  * per-emission parameters therefore exist only while an emission is active
    (on its series page). An emission the daily pass misses cannot be fully
    backfilled any more: ``archive`` mode re-imports the eight active series
    and reports catalogue emissions missing from ``bond_series`` at WARNING —
    those need a manual (PDF-based) backfill.

``rate_rule`` classification (from the "Oprocentowanie" row):
  * ``cpi_12m+margin``  — "… + inflacja" (COI, ROS, EDO, ROD)  -> margin = the "marża X%" add-on
  * ``nbp_ref+margin``  — "… stopa referencyjna NBP + X%" (ROR, DOR) -> margin = the NBP add-on
  * ``fixed``           — a flat annual rate (OTS, TOS)        -> margin = the flat rate

Since the rebuild the DOR page no longer publishes its margin ("marży wskazanej
w Liście emisyjnym" — PDF only), so an emission whose margin cannot be parsed
is **skipped with a WARNING and listed in the summary's ``unpriced``** rather
than stored with a guessed zero margin that would misprice it.

Modes (the importer runs as a CronJob reusing the openst image):
  full        — ``--mode full``         scrape all 8 series pages (initial import)
  incremental — ``--mode incremental``  discover series pages from /oferta, scrape them (daily CronJob)
  archive     — ``--mode archive``      re-scrape the 8 active series and diff the site's
                                        emission catalogue (JSON API) against bond_series,
                                        reporting gaps at WARNING (monthly CronJob)

Every run logs one INFO line per emission page discovered and per symbol newly
inserted (duplicates log at DEBUG only), so ``kubectl logs`` on a CronJob pod
shows what the run did; the last stdout line stays the JSON summary.
"""

from __future__ import annotations

import argparse
import calendar
import json
import logging
import re
import sys
import time
from datetime import date, timedelta
from decimal import Decimal

import httpx
from bs4 import BeautifulSoup

from src import db

# One log line per event, on stdout, so `kubectl logs` on a CronJob pod shows what
# a run discovered and imported instead of going silent until the final summary.
logger = logging.getLogger("openst.bond_series")

BASE = "https://www.obligacjeskarbowe.pl"
OFFER_URL = f"{BASE}/oferta"
# Per-series page path template (the slug is the path segment of /oferta/{slug}).
SERIES_PATH = "/oferta/{slug}"
# The JSON API behind the JS /listy-emisyjne page: every emission per series
# (``?archive=false`` current, ``?archive=true`` historical), no rate data.
TABLE_FILTER_URL = f"{BASE}/api/modules/treasury-bond-table-filter-options"
USER_AGENT = "Mozilla/5.0"
REQUEST_TIMEOUT = 30.0
SLEEP_BETWEEN = 0.5  # polite pause between per-page fetches
# An archive-catalogue emission is "recent" (warned per emission) when its issue
# date falls within this window — a sale window the daily pass could have missed.
# Older gaps are pre-rebuild catalogue incompleteness: counted, not spammed.
RECENT_GAP_DAYS = 180

# Series-page slug per series code (path segment of /oferta/{slug}). The 2026-12
# rebuild renamed the ROR slug (obligacje-roczne-ror -> obligacje-1-roczne-ror);
# the rest kept their slugs.
SERIES_SLUGS = {
    "OTS": "obligacje-3-miesieczne-ots",
    "ROR": "obligacje-1-roczne-ror",
    "DOR": "obligacje-2-letnie-dor",
    "TOS": "obligacje-3-letnie-tos",
    "COI": "obligacje-4-letnie-coi",
    "ROS": "obligacje-6-letnie-ros",
    "EDO": "obligacje-10-letnie-edo",
    "ROD": "obligacje-12-letnie-rod",
}

# Term in months per series code (from the product name: "3-miesięczne", "roczne", …).
TERM_MONTHS = {
    "OTS": 3,
    "ROR": 12,
    "DOR": 24,
    "TOS": 36,
    "COI": 48,
    "ROS": 72,
    "EDO": 120,
    "ROD": 144,
}

# Redemption fee `b` (PLN per bond) per series, used as a fallback when the page's
# fee prose is absent (e.g. OTS has no fee). Values reflect the current published
# schedule as of 2026-12.
FEE_DEFAULT = {
    "OTS": Decimal("0"),
    "ROR": Decimal("0.50"),
    "DOR": Decimal("0.70"),
    "TOS": Decimal("1.00"),
    "COI": Decimal("2.00"),
    "ROS": Decimal("2.00"),
    "EDO": Decimal("3.00"),
    "ROD": Decimal("3.00"),
}

# Series-page links on the aggregate page, e.g.
#   href="https://www.obligacjeskarbowe.pl/oferta/obligacje-10-letnie-edo"
_OFFER_SERIES_RE = re.compile(r'href="(?:https?://www\.obligacjeskarbowe\.pl)?(/oferta/[a-z0-9\-]+)"')

# The <title> carries the product name with a site suffix, e.g.
#   "Obligacje 10-letnie EDO - Obligacje skarbowe"
_TITLE_SUFFIX_RE = re.compile(r"\s*-\s*Obligacje skarbowe\s*$", re.I)

_SYMBOL_RE = re.compile(r"\b([A-Za-z]{3}\d{4})\b")
_PL_DATE_RE = re.compile(r"(\d{2})\.(\d{2})\.(\d{4})")


class BondFetchError(RuntimeError):
    """Raised when obligacjeskarbowe.pl returns a non-200 for a fetch."""


# ---------------------------------------------------------------------------
# small text helpers
# ---------------------------------------------------------------------------


def _norm(fragment: str) -> str:
    """Normalise whitespace (incl. ``&nbsp;``) in an HTML text fragment."""
    return re.sub(r"\s+", " ", fragment.replace("\xa0", " ")).strip()


def _dec(value: str) -> Decimal:
    """Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal."""
    value = value.replace("\xa0", " ").strip()
    value = re.sub(r"[^\d,.-]", "", value)
    if value in ("", "-", "."):
        return Decimal("0")
    return Decimal(value.replace(",", "."))


def _page_text(html: str) -> str:
    """Whole-page text with scripts/styles stripped and whitespace normalised."""
    soup = BeautifulSoup(html, "html.parser")
    for node in soup(["script", "style"]):
        node.decompose()
    return _norm(soup.get_text(" "))


def _parse_pl_date(fragment: str) -> date | None:
    """Parse the first ``DD.MM.YYYY`` date in a fragment (Polish format)."""
    match = _PL_DATE_RE.search(fragment)
    if not match:
        return None
    day, month, year = (int(match.group(i)) for i in (1, 2, 3))
    return date(year, month, day)


def add_months(value: date, months: int) -> date:
    """Calendar-add whole months, clamping the day to the target month's last day."""
    total = value.month - 1 + months
    year = value.year + total // 12
    month = total % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


# ---------------------------------------------------------------------------
# detail-page parsing
# ---------------------------------------------------------------------------


def parse_detail_list(html: str) -> dict[str, str]:
    """Extract the product-details table rows into a ``{label: value}`` map.

    Since the 2026-12 rebuild the details are a two-column table: the label cell
    holds a plain ``<p>`` (sometimes wrapped in a
    ``span.product-details__list-label``) and the value cell is the next ``<td>``.
    Parsing is scoped to the table that carries the "Seria" row so unrelated
    tables elsewhere on the page (RRSO boilerplate, interest tables) cannot
    shadow the product rows. Labels are lower-cased and de-colonised; values are
    whitespace-normalised (trailing helper links like "Zobacz list emisyjny" keep
    their text, as before — callers extract what they need from it). The first
    occurrence of a label wins.
    """
    soup = BeautifulSoup(html, "html.parser")
    table = None
    for tr in soup.find_all("tr"):
        tds = tr.find_all("td", recursive=False)
        if len(tds) >= 2 and _norm(tds[0].get_text(" ")).rstrip(":").strip().lower().startswith("seria"):
            table = tr.find_parent("table")
            break
    if table is None:
        return {}
    items: dict[str, str] = {}
    for tr in table.find_all("tr"):
        tds = tr.find_all("td", recursive=False)
        if len(tds) < 2:
            continue  # section-header rows carry a single colspan cell
        key = _norm(tds[0].get_text(" ")).rstrip(":").strip().lower()
        if key and key not in items:
            items[key] = _norm(tds[1].get_text(" "))
    return items


def _row(items: dict[str, str], prefix: str) -> str | None:
    """First value whose normalised label starts with ``prefix`` (ASCII-safe)."""
    for key, value in items.items():
        if key.startswith(prefix):
            return value
    return None


def _classify_rate(rate_text: str) -> str:
    """Map the "Oprocentowanie" prose to a ``rate_rule`` value."""
    lowered = rate_text.lower()
    if "inflacja" in lowered or "cpi" in lowered:
        return "cpi_12m+margin"
    if "nbp" in lowered or "referencyjn" in lowered or "wibor" in lowered:
        return "nbp_ref+margin"
    return "fixed"


def _extract_margin(rate_text: str, rate_rule: str) -> Decimal | None:
    """Pull the rate/margin percentage out of the "Oprocentowanie" prose.

    * cpi-linked  -> the "marża X%" add-on (the ongoing margin over inflation)
    * NBP-indexed -> the "NBP + X%" add-on
    * fixed       -> the flat "X%" annual rate (first percentage in the prose)

    Returns ``None`` when the prose carries no parseable margin — since the
    2026-12 rebuild some series (DOR) publish the margin only in the emission's
    list-emisyjny PDF. Falling back to the first percentage here would store the
    *introductory* rate as the ongoing margin and misprice the bond, so the
    caller skips the emission instead (see :func:`parse_emission`).
    """
    if rate_rule == "cpi_12m+margin":
        match = re.search(r"marż[aę]\s+([\d,]+)\s*%", rate_text, flags=re.I)
        if match:
            return _dec(match.group(1))
        return None
    if rate_rule == "nbp_ref+margin":
        match = re.search(r"nbp\s*\+?\s*([\d,]+)\s*%", rate_text, flags=re.I)
        if match:
            return _dec(match.group(1))
        return None
    match = re.search(r"([\d,]+)\s*%", rate_text)
    if match:
        return _dec(match.group(1))
    return None


def _extract_fee(page_text: str, series_code: str) -> Decimal:
    """Redemption fee ``b``: the *last* "opłata wynosi X zł" (current schedule),
    falling back to the per-series default when the prose is absent."""
    fees = re.findall(r"opłata wynosi ([\d,]+)\s*zł", page_text, flags=re.I)
    if fees:
        return _dec(fees[-1])
    return FEE_DEFAULT.get(series_code, Decimal("0"))


def parse_emission(html: str) -> dict | None:
    """Parse one series page into a ``bond_series`` row dict.

    Returns ``None`` when the page has no usable "Seria" row or sale dates (e.g.
    a page without a currently-active emission) so callers can skip it
    gracefully. ``margin`` is ``None`` when the page does not publish the
    ongoing margin — callers must not store such a row (see :func:`_extract_margin`).
    """
    items = parse_detail_list(html)
    seria = _row(items, "seria")
    if not seria:
        return None

    symbol_match = _SYMBOL_RE.search(seria)
    if not symbol_match:
        return None
    symbol = symbol_match.group(1).upper()
    series_code = symbol[:3]

    title_match = re.search(r"<title[^>]*>(.*?)</title>", html, flags=re.S | re.I)
    name = _TITLE_SUFFIX_RE.sub("", _norm(title_match.group(1))).strip() if title_match else ""
    if not name:
        name = f"Obligacje {series_code}"

    issue_date = _parse_pl_date(_row(items, "sprzeda") or "")
    if issue_date is None:
        return None
    term_months = TERM_MONTHS.get(series_code, 0)

    rate_text = _row(items, "oprocentowanie") or ""
    rate_rule = _classify_rate(rate_text)
    margin = _extract_margin(rate_text, rate_rule)

    return {
        "symbol": symbol,
        "name": name,
        "series_code": series_code,
        "issue_date": issue_date,
        "maturity_date": add_months(issue_date, term_months),
        "term_months": term_months,
        "rate_rule": rate_rule,
        "margin": margin,
        "fee_b": _extract_fee(_page_text(html), series_code),
        "nominal": Decimal("100.00"),
    }


# ---------------------------------------------------------------------------
# offer-page parsing (incremental entry point)
# ---------------------------------------------------------------------------


def parse_offer_series(html: str) -> list[str]:
    """Series page paths (``/oferta/{slug}``) listed on the current-offer page,
    de-duplicated and in page order."""
    seen: set[str] = set()
    urls: list[str] = []
    for path in _OFFER_SERIES_RE.findall(html):
        if path not in seen:
            seen.add(path)
            urls.append(path)
    return urls


# ---------------------------------------------------------------------------
# archive catalogue (JSON API behind the JS /listy-emisyjne page)
# ---------------------------------------------------------------------------


def parse_archive_catalogue(payload: list) -> list[tuple[str, str, str, date | None]]:
    """Emission ``(series_code, symbol, url_id, issue_date)`` rows from the
    treasury-bond table filter-options API payload.

    Each entry is ``{"id", "name", "category", "tables": [{"id", "label"}, …]}``;
    only the eight modern series are kept (the API also carries legacy
    POS/DOS/TOZ/KOS codes, which have no term map and are out of scope). The
    symbol is read from the entry ``name`` (authoritative display code, possibly
    suffixed with e.g. " - OSTATNI RAZ W OFERCIE"); ``id`` is the raw lowercase
    URL id. The issue date is the start of the first interest-period table label
    (``"2026-12-01 -> 2027-12-01"``), which for a modern emission is its issue
    date; ``None`` when no label carries a parseable date.
    """
    iso_date_re = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
    rows: list[tuple[str, str, str, date | None]] = []
    for entry in payload:
        if not isinstance(entry, dict):
            continue
        series = str(entry.get("category", "")).upper()
        if series not in SERIES_SLUGS:
            continue
        match = _SYMBOL_RE.search(str(entry.get("name", "")))
        if not match:
            continue
        issue_date = None
        tables = entry.get("tables") or []
        if tables and isinstance(tables[0], dict):
            label = str(tables[0].get("label", ""))
            date_match = iso_date_re.search(label)
            if date_match:
                year, month, day = (int(date_match.group(i)) for i in (1, 2, 3))
                issue_date = date(year, month, day)
        rows.append((series, match.group(1).upper(), str(entry.get("id", "")), issue_date))
    return rows


# ---------------------------------------------------------------------------
# fetching
# ---------------------------------------------------------------------------


def fetch_page(path_or_url: str) -> str:
    """GET a page (following redirects); raise :class:`BondFetchError` on a non-200."""
    url = path_or_url if path_or_url.startswith("http") else BASE + path_or_url
    response = httpx.get(
        url,
        headers={"User-Agent": USER_AGENT},
        timeout=REQUEST_TIMEOUT,
        follow_redirects=True,
    )
    if response.status_code != 200:
        raise BondFetchError(f"{url} -> HTTP {response.status_code}")
    return response.text


def fetch_json(path_or_url: str, params: dict | None = None):
    """GET a JSON endpoint (following redirects); raise :class:`BondFetchError` on a non-200."""
    url = path_or_url if path_or_url.startswith("http") else BASE + path_or_url
    response = httpx.get(
        url,
        headers={"User-Agent": USER_AGENT},
        params=params,
        timeout=REQUEST_TIMEOUT,
        follow_redirects=True,
    )
    if response.status_code != 200:
        raise BondFetchError(f"{url} -> HTTP {response.status_code}")
    return response.json()


def _sleep() -> None:
    if SLEEP_BETWEEN > 0:
        time.sleep(SLEEP_BETWEEN)


def configure_logging(level: int = logging.INFO) -> None:
    """Route importer log lines to stdout (the summary JSON stays on stdout too).

    Only the standalone Job/CronJob entry point (:func:`main`) calls this, and it
    defers to :func:`logging.basicConfig`: a root logger that is already
    configured (the API process importing this module, pytest's logging plugin)
    is left untouched.
    """
    logging.basicConfig(
        stream=sys.stdout,
        level=level,
        format="%(asctime)s %(levelname)-7s %(message)s",
    )
    logging.getLogger("openst").setLevel(level)


# ---------------------------------------------------------------------------
# run
# ---------------------------------------------------------------------------


def _scrape_series_pages(paths: list[str]) -> tuple[list[dict], list[str]]:
    """Fetch each series page and parse its active emission.

    Returns ``(emissions, unpriced)`` — emissions with a parseable margin, and
    the symbols whose pages do not publish one (skipped: a guessed zero margin
    would misprice the bond).
    """
    emissions: list[dict] = []
    unpriced: list[str] = []
    for i, path in enumerate(paths):
        if i:
            _sleep()
        page = fetch_page(path)
        emission = parse_emission(page)
        if emission is None:
            logger.warning("bond_series: no emission rows on %s — skipped", path)
            continue
        if emission["margin"] is None:
            logger.warning(
                "bond_series: %s margin not published on %s (list emisyjny PDF only) — skipped",
                emission["symbol"],
                path,
            )
            unpriced.append(emission["symbol"])
            continue
        emissions.append(emission)
        logger.info(
            "bond_series: parsed %s series=%s issue=%s %s margin=%s fee=%s",
            emission["symbol"],
            emission["series_code"],
            emission["issue_date"],
            emission["rate_rule"],
            emission["margin"],
            emission["fee_b"],
        )
    return emissions, unpriced


def _archive_catalogue() -> list[tuple[str, str, str, date | None]]:
    """Every modern-series emission from the table filter-options API (current + archive)."""
    rows: list[tuple[str, str, str, date | None]] = []
    for archive in ("false", "true"):
        _sleep()
        payload = fetch_json(TABLE_FILTER_URL, params={"archive": archive})
        rows.extend(parse_archive_catalogue(payload))
    seen: set[str] = set()
    unique: list[tuple[str, str, str, date | None]] = []
    for row in rows:
        if row[1] not in seen:
            seen.add(row[1])
            unique.append(row)
    return unique


def _db_symbols(conn) -> set[str]:
    with conn.cursor() as cur:
        cur.execute("SELECT symbol FROM openst.bond_series")
        return {row[0] for row in cur.fetchall()}


def run(mode: str) -> dict:
    """Fetch (and, with a DB, insert) emissions for a mode; returns a summary dict."""
    started = time.monotonic()
    logger.info("bond_series: starting mode=%s", mode)

    if mode == "archive":
        return _run_archive(started)

    if mode == "full":
        # Authoritative pass: one page per series (all eight), robust even if a
        # series drops off the aggregated offer page.
        paths = [SERIES_PATH.format(slug=slug) for slug in SERIES_SLUGS.values()]
    elif mode == "incremental":
        offer_html = fetch_page(OFFER_URL)
        paths = parse_offer_series(offer_html)
        logger.info("bond_series: %s lists %d series page(s)", OFFER_URL, len(paths))
    else:
        raise ValueError(f"unknown mode: {mode}")

    emissions, unpriced = _scrape_series_pages(paths)

    summary: dict = {"mode": mode, "fetched": len(paths), "emissions": len(emissions)}
    symbols = [e["symbol"] for e in emissions]
    if any(symbols):
        summary["symbols"] = symbols
    if unpriced:
        summary["unpriced"] = unpriced

    if db.database_url():
        conn = db.get_conn()
        try:
            summary["inserted"] = upsert_bonds(conn, emissions)
        finally:
            conn.close()
    else:
        logger.info("bond_series: DATABASE_URL not set — dry run, nothing written")

    logger.info(
        "bond_series: done mode=%s fetched=%d parsed=%d inserted=%s in %.1fs",
        mode,
        summary["fetched"],
        summary["emissions"],
        summary.get("inserted", "n/a"),
        time.monotonic() - started,
    )
    return summary


def _run_archive(started: float) -> dict:
    """Monthly pass: re-import the eight active series, then diff the site's
    emission catalogue (JSON API) against ``bond_series``.

    Since the 2026-12 rebuild the catalogue API publishes no parameters for
    historical emissions, so catalogue rows missing from the table are reported
    at WARNING (manual PDF backfill) instead of being inserted with guessed
    values.
    """
    catalogue = _archive_catalogue()
    logger.info(
        "bond_series: table filter-options API enumerates %d modern-series emission(s)",
        len(catalogue),
    )
    paths = [SERIES_PATH.format(slug=slug) for slug in SERIES_SLUGS.values()]
    emissions, unpriced = _scrape_series_pages(paths)

    summary: dict = {
        "mode": "archive",
        "catalogue": len(catalogue),
        "fetched": len(paths),
        "emissions": len(emissions),
    }
    symbols = [e["symbol"] for e in emissions]
    if any(symbols):
        summary["symbols"] = symbols
    if unpriced:
        summary["unpriced"] = unpriced

    catalogue_dates = {symbol: issue for _series, symbol, _url_id, issue in catalogue}
    if db.database_url():
        conn = db.get_conn()
        try:
            summary["inserted"] = upsert_bonds(conn, emissions)
            known = _db_symbols(conn) | set(symbols)
        finally:
            conn.close()
    else:
        logger.info("bond_series: DATABASE_URL not set — dry run, nothing written")
        known = set(symbols)

    # Gap reporting, recency-aware: the new catalogue API enumerates ~730 emissions
    # while bond_series holds the ~470 the old site ever listed, so the diff is
    # dominated by one-off pre-rebuild catalogue gaps. Those are counted once in the
    # summary; only emissions whose sale window could plausibly have been missed by
    # the daily pass (issued within the last RECENT_GAP_DAYS) warn per emission.
    missing = sorted(set(catalogue_dates) - known)
    cutoff = date.today() - timedelta(days=RECENT_GAP_DAYS)
    missing_recent = sorted(s for s in missing if (catalogue_dates.get(s) or date.min) >= cutoff)
    summary["missing"] = missing
    if missing_recent:
        summary["missing_recent"] = missing_recent
        for symbol in missing_recent:
            logger.warning(
                "bond_series: catalogue emission %s (issued %s) not in bond_series — the site "
                "no longer publishes its parameters (list emisyjny PDF only); backfill manually",
                symbol,
                catalogue_dates.get(symbol),
            )
    historical_gaps = len(missing) - len(missing_recent)
    if historical_gaps:
        logger.info(
            "bond_series: %d historical catalogue emission(s) not in bond_series "
            "(pre-rebuild catalogue gaps) — listed in the summary",
            historical_gaps,
        )

    logger.info(
        "bond_series: done mode=archive catalogue=%d fetched=%d parsed=%d inserted=%s missing=%d in %.1fs",
        summary["catalogue"],
        summary["fetched"],
        summary["emissions"],
        summary.get("inserted", "n/a"),
        len(missing),
        time.monotonic() - started,
    )
    return summary


def upsert_bonds(conn, emissions: list[dict]) -> int:
    """Insert emissions into ``openst.bond_series``, ignoring duplicate symbols.

    Emissions are immutable once published, so re-imports of a known symbol are
    no-ops (``ON CONFLICT DO NOTHING``). Returns the number of rows inserted.

    Every newly inserted symbol logs at INFO (that is the signal a scheduled run
    really picked something up); duplicates already in the table log at DEBUG, so
    a no-op run stays short.
    """
    inserted = 0
    with conn.cursor() as cur:
        for e in emissions:
            cur.execute(
                """
                INSERT INTO openst.bond_series (
                    symbol, name, series_code, issue_date, maturity_date,
                    term_months, rate_rule, margin, fee_b, nominal
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (symbol) DO NOTHING
                """,
                (
                    e["symbol"],
                    e["name"],
                    e["series_code"],
                    e["issue_date"],
                    e["maturity_date"],
                    e["term_months"],
                    e["rate_rule"],
                    e["margin"],
                    e["fee_b"],
                    e["nominal"],
                ),
            )
            if cur.rowcount:
                logger.info(
                    "bond_series: inserted %s (issue %s, %s margin %s)",
                    e["symbol"],
                    e["issue_date"],
                    e["rate_rule"],
                    e["margin"],
                )
            else:
                logger.debug("bond_series: %s already present — kept existing row", e["symbol"])
            inserted += cur.rowcount
    conn.commit()
    return inserted


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="src.importers.bond_series",
        description=(
            "Import retail savings-bond emissions from obligacjeskarbowe.pl "
            "into openst.bond_series."
        ),
    )
    parser.add_argument(
        "--mode",
        choices=["full", "incremental", "archive"],
        default="incremental",
        help=(
            "full = all 8 series pages (initial import); "
            "incremental = series pages discovered from /oferta (default, daily CronJob); "
            "archive = re-import active series + diff the emission catalogue API (monthly CronJob)"
        ),
    )
    args = parser.parse_args(argv)
    configure_logging()
    summary = run(args.mode)
    print(json.dumps(summary, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
