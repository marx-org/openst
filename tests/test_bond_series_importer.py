"""Bond-series importer unit tests (D79 19.4 — reworked for the 2026-12 site rebuild, openst#37).

The obligacjeskarbowe.pl series pages (``/oferta/{slug}``) carry a two-column
product-details table (label cell + value cell rows) plus a redemption-fee
schedule in prose. Tests run against the captured per-series fixtures
(``fixtures/obligacjeskarbowe/*.html``, December 2026 emissions), the captured
``/oferta`` aggregate page, and the captured table filter-options API payloads
(``fixtures/obligacjeskarbowe/table_filter_options_*.json``), plus synthetic
snippets for the parsing edge cases. The live site always renders the
*currently-active* emission per series, so each fixture is one emission.
"""

import json
import logging
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import httpx
import pytest

from src import db
from src.importers import bond_series as b

needs_pg = pytest.mark.skipif(
    not db.database_url(),
    reason="DATABASE_URL not set (run via docker compose --profile test)",
)

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "obligacjeskarbowe"
_SERIES_BY_SLUG = {slug: code for code, slug in b.SERIES_SLUGS.items()}


def _fixture(name: str) -> str:
    return (FIXTURE_DIR / name).read_text(encoding="utf-8")


def _fixture_json(name: str):
    return json.loads((FIXTURE_DIR / name).read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# add_months — calendar arithmetic
# ---------------------------------------------------------------------------


def test_add_months_same_year():
    assert b.add_months(date(2026, 9, 1), 3) == date(2026, 12, 1)


def test_add_months_rolls_year():
    assert b.add_months(date(2026, 9, 1), 12) == date(2027, 9, 1)
    assert b.add_months(date(2026, 9, 1), 120) == date(2036, 9, 1)


def test_add_months_clamps_day():
    # 31st + 1 month lands on the last day of the (shorter) target month.
    assert b.add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert b.add_months(date(2024, 1, 31), 1) == date(2024, 2, 29)  # leap


def test_add_months_zero():
    assert b.add_months(date(2026, 9, 1), 0) == date(2026, 9, 1)


# ---------------------------------------------------------------------------
# scalar helpers
# ---------------------------------------------------------------------------


def test_parse_pl_date():
    assert b._parse_pl_date("01.12.2026 - 31.12.2026") == date(2026, 12, 1)
    assert b._parse_pl_date("no date here") is None


def test_dec_comma_and_suffix():
    assert b._dec("5,35%") == Decimal("5.35")
    assert b._dec("100,00 zł") == Decimal("100.00")
    assert b._dec("2,00") == Decimal("2.00")
    assert b._dec("garbage") == Decimal("0")


def test_classify_rate():
    assert b._classify_rate("5,35% … + inflacja") == "cpi_12m+margin"
    assert b._classify_rate("… stopa referencyjna NBP + 0,15%") == "nbp_ref+margin"
    assert b._classify_rate("2,00% w skali roku, stałe") == "fixed"


def test_extract_margin_per_rule():
    assert b._extract_margin("5,35% …, marża 2,00% + inflacja", "cpi_12m+margin") == Decimal("2.00")
    assert b._extract_margin("4,00% …, stopa referencyjna NBP+0,00%", "nbp_ref+margin") == Decimal("0.00")
    assert b._extract_margin("4,40%, stałe przez cały okres", "fixed") == Decimal("4.40")


def test_extract_margin_none_when_not_published():
    # Since the 2026-12 rebuild the DOR page points at the list emisyjny PDF
    # instead of publishing the margin. A guessed fallback (e.g. the introductory
    # rate) would misprice the bond, so the prose-without-margin must yield None.
    dor = (
        "4,15% Oprocentowanie w skali roku, w pierwszym, miesięcznym okresie "
        "odsetkowym. Oprocentowanie zmienne ? W kolejnych okresach odsetkowych "
        "wyznaczane na podstawie stopy referencyjnej NBP i marży wskazanej w "
        "Liście emisyjnym."
    )
    assert b._extract_margin(dor, "nbp_ref+margin") is None
    assert b._extract_margin("5,35% w pierwszym okresie", "cpi_12m+margin") is None
    assert b._extract_margin("brak danych", "fixed") is None


def test_extract_fee_last_occurrence_and_fallback():
    # A page can carry two fee schedules (old + current); the LAST is the live one.
    text = "Opłata wynosi 2,00 zł od każdej. … Nowa: opłata wynosi 3,00 zł od każdej."
    assert b._extract_fee(text, "EDO") == Decimal("3.00")
    # No fee prose at all -> per-series default.
    assert b._extract_fee("brak opłat", "OTS") == Decimal("0")
    assert b._extract_fee("brak opłat", "TOS") == Decimal("1.00")


# ---------------------------------------------------------------------------
# parse_detail_list — the rebuilt two-column table
# ---------------------------------------------------------------------------


def test_parse_detail_list_rows():
    html = (
        "<table><tbody>"
        '<tr><td colspan="2"><p><strong> Co warto wiedzieć?</strong></p></td></tr>'
        '<tr><td> <p style="text-align:left"> Seria</p> </td>'
        '<td> EDO1236<br/> <a href="/listy-emisyjne?id=edo1236">Zobacz list emisyjny</a></td></tr>'
        '<tr><td> <p style="text-align:left"> Oprocentowanie</p> </td>'
        "<td> 5,35% … marża 2,00% + inflacja</td></tr>"
        '<tr><td> <p><span class="product-details__list-label">&nbsp;Sprzedaż:</span></p> </td>'
        "<td>&nbsp;01.12.2026 - 31.12.2026</td></tr>"
        "</tbody></table>"
    )
    items = b.parse_detail_list(html)
    assert items["seria"].startswith("EDO1236")
    assert items["oprocentowanie"] == "5,35% … marża 2,00% + inflacja"
    assert items["sprzedaż"] == "01.12.2026 - 31.12.2026"


def test_parse_detail_list_scoped_to_the_product_table():
    # Unrelated tables elsewhere on the page (RRSO boilerplate, interest tables)
    # must not contribute rows: parsing is anchored on the table that carries
    # the "Seria" row (each real page has exactly one such table).
    html = (
        "<table><tr><td>Oprocentowanie</td><td>9,99% decoy</td></tr>"
        "<tr><td>Sprzedaż</td><td>01.01.1999 - 01.01.2000 decoy</td></tr></table>"
        "<table><tbody>"
        "<tr><td><p>Seria</p></td><td>EDO1236</td></tr>"
        "<tr><td><p>Sprzedaż</p></td><td>01.12.2026 - 31.12.2026</td></tr>"
        "</tbody></table>"
    )
    items = b.parse_detail_list(html)
    assert items["seria"] == "EDO1236"
    assert items["sprzedaż"] == "01.12.2026 - 31.12.2026"
    assert "oprocentowanie" not in items


def test_parse_detail_list_empty_for_unrelated_html():
    assert b.parse_detail_list("<html><body><p>nothing</p></body></html>") == {}


def test_parse_detail_list_fixture_edo():
    items = b.parse_detail_list(_fixture("edo.html"))
    assert items["seria"].startswith("EDO1236")
    assert items["sprzedaż"] == "01.12.2026 - 31.12.2026"
    assert "marża 2,00%" in items["oprocentowanie"]


# ---------------------------------------------------------------------------
# parse_emission — captured fixtures (all eight series, December 2026 emissions)
# ---------------------------------------------------------------------------


_EXPECTED = {
    # fixture: (symbol, series, rate_rule, margin, fee_b, issue, maturity, months)
    "ots":  ("OTS0327", "OTS", "fixed",           Decimal("2.00"), Decimal("0"),    date(2026, 12, 1), date(2027, 3, 1), 3),
    "ror":  ("ROR1227", "ROR", "nbp_ref+margin",  Decimal("0.00"), Decimal("0.50"), date(2026, 12, 1), date(2027, 12, 1), 12),
    # DOR stopped publishing its margin on the page in the 2026-12 rebuild —
    # the row parses but carries margin=None so the caller skips it.
    "dor":  ("DOR1228", "DOR", "nbp_ref+margin",  None,            Decimal("0.70"), date(2026, 12, 1), date(2028, 12, 1), 24),
    "tos":  ("TOS1229", "TOS", "fixed",           Decimal("4.40"), Decimal("1.00"), date(2026, 12, 1), date(2029, 12, 1), 36),
    "coi":  ("COI1230", "COI", "cpi_12m+margin",  Decimal("1.50"), Decimal("2.00"), date(2026, 12, 1), date(2030, 12, 1), 48),
    "ros":  ("ROS1232", "ROS", "cpi_12m+margin",  Decimal("2.00"), Decimal("2.00"), date(2026, 12, 1), date(2032, 12, 1), 72),
    "edo":  ("EDO1236", "EDO", "cpi_12m+margin",  Decimal("2.00"), Decimal("3.00"), date(2026, 12, 1), date(2036, 12, 1), 120),
    "rod":  ("ROD1238", "ROD", "cpi_12m+margin",  Decimal("2.50"), Decimal("3.00"), date(2026, 12, 1), date(2038, 12, 1), 144),
}


@pytest.mark.parametrize("fixture", list(_EXPECTED))
def test_parse_emission_fixture(fixture):
    e = b.parse_emission(_fixture(f"{fixture}.html"))
    assert e is not None
    symbol, series, rule, margin, fee, issue, maturity, months = _EXPECTED[fixture]
    assert e["symbol"] == symbol
    assert e["series_code"] == series
    assert e["rate_rule"] == rule
    assert e["margin"] == margin
    assert e["fee_b"] == fee
    assert e["issue_date"] == issue
    assert e["maturity_date"] == maturity
    assert e["term_months"] == months
    assert e["nominal"] == Decimal("100.00")
    assert e["name"]  # a non-empty product name


def test_parse_emission_name_strips_site_suffix():
    # The new page title is "Obligacje 10-letnie EDO - Obligacje skarbowe";
    # the stored name keeps the product part (matching the pre-rebuild rows).
    e = b.parse_emission(_fixture("edo.html"))
    assert e["name"] == "Obligacje 10-letnie EDO"


def test_parse_emission_none_without_series_row():
    assert b.parse_emission("<html><body><h1>Obligacje</h1><p>no list</p></body></html>") is None


# ---------------------------------------------------------------------------
# parse_offer_series (incremental entry point)
# ---------------------------------------------------------------------------


def test_parse_offer_series_eight_unique():
    urls = b.parse_offer_series(_fixture("oferta.html"))
    assert len(urls) == 8
    assert len(set(urls)) == 8  # de-duplicated
    assert all(u.startswith("/oferta/") and u.count("/") == 2 for u in urls)
    assert "/oferta/obligacje-10-letnie-edo" in urls
    assert "/oferta/obligacje-1-roczne-ror" in urls  # the renamed ROR slug


def test_parse_offer_series_empty_for_unrelated():
    assert b.parse_offer_series("<html></html>") == []


# ---------------------------------------------------------------------------
# parse_archive_catalogue (table filter-options API)
# ---------------------------------------------------------------------------


def test_parse_archive_catalogue_fixtures():
    active = b.parse_archive_catalogue(_fixture_json("table_filter_options_active.json"))
    archive = b.parse_archive_catalogue(_fixture_json("table_filter_options_archive.json"))
    assert len(active) == 451
    assert len(archive) == 281
    symbols = {sym for _s, sym, _i, _d in active + archive}
    assert len(symbols) == 730  # 2 emissions appear in both payloads
    # Only the eight modern series — legacy POS/DOS/TOZ/KOS are filtered out.
    assert {series for series, _sym, _i, _d in active + archive} == set(b.SERIES_SLUGS)
    # The issue date comes from the first interest-period table label.
    dates = {sym: issued for _s, sym, _i, issued in active + archive}
    assert dates["EDO1236"] == date(2026, 12, 1)
    assert dates["ROD1033"] == date(2021, 10, 1)
    assert all(issued is not None for issued in dates.values())


def test_parse_archive_catalogue_name_suffix_and_dates():
    payload = [
        {  # modern emission with a "last time offered" name suffix
            "id": "edo9999",
            "name": "EDO9999 - OSTATNI RAZ W OFERCIE",
            "category": "edo",
            "tables": [{"id": 1, "label": "2026-12-01 -> 2027-12-01"}],
        },
        {  # legacy series — out of scope
            "id": "toz0725",
            "name": "TOZ0725 - OSTATNI RAZ W OFERCIE",
            "category": "toz",
            "tables": [{"id": 2, "label": "2022-07-01 -> 2023-01-01"}],
        },
        {  # no tables -> unknown issue date
            "id": "coi8888",
            "name": "COI8888",
            "category": "coi",
            "tables": [],
        },
        "not-a-dict",
    ]
    assert b.parse_archive_catalogue(payload) == [
        ("EDO", "EDO9999", "edo9999", date(2026, 12, 1)),
        ("COI", "COI8888", "coi8888", None),
    ]


def test_parse_archive_catalogue_empty_for_unrelated():
    assert b.parse_archive_catalogue([]) == []


# ---------------------------------------------------------------------------
# fetch_page / fetch_json — mocked httpx.get
# ---------------------------------------------------------------------------


def test_fetch_page_returns_text_on_200(monkeypatch):
    def fake_get(url, **kwargs):
        return httpx.Response(200, text="OK", request=httpx.Request("GET", url))

    monkeypatch.setattr(b.httpx, "get", fake_get)
    assert b.fetch_page("/oferta/obligacje-10-letnie-edo") == "OK"


def test_fetch_page_full_url_passthrough(monkeypatch):
    seen = []

    def fake_get(url, **kwargs):
        seen.append(url)
        return httpx.Response(200, text="OK", request=httpx.Request("GET", url))

    monkeypatch.setattr(b.httpx, "get", fake_get)
    b.fetch_page(b.OFFER_URL)
    assert seen == [b.OFFER_URL]


def test_fetch_page_raises_on_non_200(monkeypatch):
    def fake_get(url, **kwargs):
        return httpx.Response(404, text="nope", request=httpx.Request("GET", url))

    monkeypatch.setattr(b.httpx, "get", fake_get)
    with pytest.raises(b.BondFetchError):
        b.fetch_page("/oferta/obligacje-10-letnie-edo")


def test_fetch_json_passes_params_and_parses(monkeypatch):
    seen = []

    def fake_get(url, **kwargs):
        seen.append((url, kwargs.get("params")))
        return httpx.Response(
            200, text='[{"id": 1}]', request=httpx.Request("GET", url)
        )

    monkeypatch.setattr(b.httpx, "get", fake_get)
    assert b.fetch_json(b.TABLE_FILTER_URL, params={"archive": "true"}) == [{"id": 1}]
    assert seen == [(b.TABLE_FILTER_URL, {"archive": "true"})]


def test_fetch_json_raises_on_non_200(monkeypatch):
    def fake_get(url, **kwargs):
        return httpx.Response(500, text="boom", request=httpx.Request("GET", url))

    monkeypatch.setattr(b.httpx, "get", fake_get)
    with pytest.raises(b.BondFetchError):
        b.fetch_json(b.TABLE_FILTER_URL)


# ---------------------------------------------------------------------------
# run — mode plumbing (fetch mocked, DB disabled)
# ---------------------------------------------------------------------------


@pytest.fixture
def no_db(monkeypatch):
    monkeypatch.setattr(b.db, "database_url", lambda: None)


@pytest.fixture
def mock_fetch(monkeypatch):
    calls: list[str] = []

    def fake_fetch(path_or_url):
        calls.append(path_or_url)
        if path_or_url == b.OFFER_URL:
            return _fixture("oferta.html")
        slug = path_or_url.rstrip("/").rsplit("/", 1)[-1]
        return _fixture(f"{_SERIES_BY_SLUG[slug].lower()}.html")

    monkeypatch.setattr(b, "fetch_page", fake_fetch)
    monkeypatch.setattr(b.time, "sleep", lambda _s: None)
    return calls


@pytest.fixture
def mock_fetch_json(monkeypatch):
    calls: list[tuple[str, dict | None]] = []

    def fake_json(path_or_url, params=None):
        calls.append((path_or_url, params))
        name = (
            "table_filter_options_active.json"
            if (params or {}).get("archive") == "false"
            else "table_filter_options_archive.json"
        )
        return _fixture_json(name)

    monkeypatch.setattr(b, "fetch_json", fake_json)
    return calls


def test_run_full_scrapes_all_series(no_db, mock_fetch):
    summary = b.run("full")
    assert summary["mode"] == "full"
    assert summary["fetched"] == 8
    # DOR no longer publishes its margin — parsed but skipped as unpriced.
    assert summary["emissions"] == 7
    assert summary["unpriced"] == ["DOR1228"]
    assert "inserted" not in summary
    assert set(summary["symbols"]) == {v[0] for v in _EXPECTED.values()} - {"DOR1228"}
    assert set(mock_fetch) == {f"/oferta/{slug}" for slug in b.SERIES_SLUGS.values()}


def test_run_incremental_uses_offer_page(no_db, mock_fetch):
    summary = b.run("incremental")
    assert summary["mode"] == "incremental"
    assert summary["fetched"] == 8
    assert summary["emissions"] == 7
    assert summary["unpriced"] == ["DOR1228"]
    assert mock_fetch[0] == b.OFFER_URL  # the offer page is fetched first
    assert len(mock_fetch) == 9  # 1 offer page + 8 series pages
    assert set(summary["symbols"]) == {v[0] for v in _EXPECTED.values()} - {"DOR1228"}


def test_run_archive_reimports_actives_and_diffs_catalogue(no_db, mock_fetch, mock_fetch_json, monkeypatch):
    # Freeze "today" so the recency window is deterministic.
    class FrozenDate(date):
        @classmethod
        def today(cls):
            return date(2026, 12, 15)

    monkeypatch.setattr(b, "date", FrozenDate)

    summary = b.run("archive")
    assert summary["mode"] == "archive"
    assert summary["catalogue"] == 730  # union of both API payloads, de-duplicated
    assert summary["fetched"] == 8
    assert summary["emissions"] == 7
    assert summary["unpriced"] == ["DOR1228"]
    assert "inserted" not in summary  # dry run
    # Both archive flags were fetched from the table filter-options API.
    assert [params for _url, params in mock_fetch_json] == [
        {"archive": "false"},
        {"archive": "true"},
    ]
    # Dry run: nothing is known in the DB, so every catalogue emission is a gap…
    assert len(summary["missing"]) == 730 - 7
    # …but only the recently-issued ones are flagged recent (the rest are
    # pre-rebuild catalogue gaps).
    cutoff = date(2026, 12, 15) - timedelta(days=b.RECENT_GAP_DAYS)
    dates = {}
    for name in ("table_filter_options_active.json", "table_filter_options_archive.json"):
        for _series, sym, _id, issued in b.parse_archive_catalogue(_fixture_json(name)):
            dates.setdefault(sym, issued)
    expected_recent = sorted(
        s for s in summary["missing"] if (dates.get(s) or date.min) >= cutoff
    )
    assert summary["missing_recent"] == expected_recent
    assert expected_recent  # the December batch is recent — the list is non-empty
    assert len(expected_recent) < len(summary["missing"])  # the bulk is historical


def test_run_unknown_mode_raises(no_db, mock_fetch):
    with pytest.raises(ValueError):
        b.run("bogus")


def test_main_returns_zero(no_db, mock_fetch, capsys):
    assert b.main(["--mode", "full"]) == 0
    out = capsys.readouterr().out
    assert '"mode": "full"' in out or '"mode":"full"' in out


# ---------------------------------------------------------------------------
# logging — the CronJob pod must show what a run did (plan 22.0)
# ---------------------------------------------------------------------------


def test_run_logs_every_discovered_emission(no_db, mock_fetch, caplog):
    with caplog.at_level(logging.INFO, logger="openst.bond_series"):
        summary = b.run("incremental")

    text = caplog.text
    assert "bond_series: starting mode=incremental" in text
    assert "lists 8 series page(s)" in text
    for symbol in ("EDO1236", "ROD1238"):  # the current emissions in the fixtures
        assert f"bond_series: parsed {symbol} series=" in text
    assert "bond_series: DATABASE_URL not set — dry run, nothing written" in text
    assert (
        f"bond_series: done mode=incremental fetched=8 parsed={summary['emissions']} "
        "inserted=n/a" in text
    )


def test_run_logs_unpriced_emissions_as_warnings(no_db, mock_fetch, caplog):
    with caplog.at_level(logging.WARNING, logger="openst.bond_series"):
        b.run("incremental")
    assert (
        "bond_series: DOR1228 margin not published on /oferta/obligacje-2-letnie-dor "
        "(list emisyjny PDF only) — skipped" in caplog.text
    )


def test_run_logs_archive_catalogue_size(no_db, mock_fetch, mock_fetch_json, caplog):
    with caplog.at_level(logging.INFO, logger="openst.bond_series"):
        b.run("archive")
    assert (
        "bond_series: table filter-options API enumerates 730 modern-series emission(s)"
        in caplog.text
    )
    # The dry run knows only the parsed actives, so the bulk of the catalogue is
    # reported as one historical-gap line, not hundreds of warnings.
    assert "historical catalogue emission(s) not in bond_series" in caplog.text


def test_run_warns_on_a_page_without_an_emission(no_db, monkeypatch, caplog):
    monkeypatch.setattr(b, "fetch_page", lambda _path: "<html><body>blank</body></html>")
    monkeypatch.setattr(b.time, "sleep", lambda _s: None)

    with caplog.at_level(logging.WARNING, logger="openst.bond_series"):
        summary = b.run("full")

    assert summary["emissions"] == 0
    assert "no emission rows on /oferta/obligacje-3-miesieczne-ots — skipped" in caplog.text


def test_configure_logging_writes_to_stdout(capsys):
    """basicConfig is a no-op under pytest's root logger, so drive it on a clean root."""
    root = logging.getLogger()
    saved = list(root.handlers)
    for handler in saved:
        root.removeHandler(handler)
    try:
        b.configure_logging()
        b.logger.info("hello from the cron pod")
    finally:
        for handler in list(root.handlers):
            root.removeHandler(handler)
        for handler in saved:
            root.addHandler(handler)

    assert "hello from the cron pod" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# upsert_bonds — idempotent on symbol (needs Postgres)
# ---------------------------------------------------------------------------


@pytest.fixture
def conn():
    c = db.get_conn()
    db.migrate(conn=c)  # ensure openst schema/tables exist (fresh test Postgres)
    yield c
    c.close()


def _emission(symbol, **over):
    base = {
        "symbol": symbol,
        "name": f"Obligacje {symbol[:3]}",
        "series_code": symbol[:3],
        "issue_date": date(2026, 9, 1),
        "maturity_date": date(2036, 9, 1),
        "term_months": 120,
        "rate_rule": "cpi_12m+margin",
        "margin": Decimal("2.00"),
        "fee_b": Decimal("3.00"),
        "nominal": Decimal("100.00"),
    }
    base.update(over)
    return base


@needs_pg
def test_upsert_ignores_duplicate_symbols(conn):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM openst.bond_series")
    conn.commit()

    first = b.upsert_bonds(conn, [_emission("EDO9999"), _emission("ROD9999")])
    assert first == 2

    # Re-inserting a known symbol (with a *different* value) plus a new one must
    # insert only the new row and leave the existing one untouched.
    second = b.upsert_bonds(conn, [_emission("EDO9999", margin=Decimal("9.99")), _emission("COI9999")])
    assert second == 1

    with conn.cursor() as cur:
        cur.execute("SELECT margin, symbol FROM openst.bond_series WHERE symbol = %s", ("EDO9999",))
        assert cur.fetchone()[0] == Decimal("2.00")  # original value preserved
        cur.execute("SELECT count(*) FROM openst.bond_series")
        assert cur.fetchone()[0] == 3

    with conn.cursor() as cur:
        cur.execute("DELETE FROM openst.bond_series")
    conn.commit()


@needs_pg
def test_upsert_logs_new_rows_and_stays_quiet_on_duplicates(conn, caplog):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM openst.bond_series WHERE symbol IN ('EDO9997', 'ROD9997')")
    conn.commit()

    try:
        with caplog.at_level(logging.INFO, logger="openst.bond_series"):
            assert b.upsert_bonds(conn, [_emission("EDO9997"), _emission("ROD9997")]) == 2
        assert "bond_series: inserted EDO9997" in caplog.text
        assert "bond_series: inserted ROD9997" in caplog.text

        # A re-run inserts nothing, so it must not claim a new row at INFO.
        caplog.clear()
        with caplog.at_level(logging.INFO, logger="openst.bond_series"):
            assert b.upsert_bonds(conn, [_emission("EDO9997")]) == 0
        assert "bond_series: inserted" not in caplog.text

        with caplog.at_level(logging.DEBUG, logger="openst.bond_series"):
            assert b.upsert_bonds(conn, [_emission("EDO9997")]) == 0
        assert "EDO9997 already present — kept existing row" in caplog.text
    finally:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM openst.bond_series WHERE symbol IN ('EDO9997', 'ROD9997')")
        conn.commit()
