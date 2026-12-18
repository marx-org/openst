# Graph Report - openst  (2026-12-18)

## Corpus Check
- 13 files · ~16,601 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 625 nodes · 1002 edges · 29 communities
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 12 edges (avg confidence: 0.73)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `cd643bf8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Redis Cache Layer|Redis Cache Layer]]
- [[_COMMUNITY_OpenBB Dividend Client|OpenBB Dividend Client]]
- [[_COMMUNITY_FastAPI Endpoints|FastAPI Endpoints]]
- [[_COMMUNITY_Dividend History Flow|Dividend History Flow]]
- [[_COMMUNITY_Package Init|Package Init]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 15|Community 15]]
- [[_COMMUNITY_Community 16|Community 16]]
- [[_COMMUNITY_Community 17|Community 17]]
- [[_COMMUNITY_Community 18|Community 18]]
- [[_COMMUNITY_Community 19|Community 19]]
- [[_COMMUNITY_Community 20|Community 20]]
- [[_COMMUNITY_Community 21|Community 21]]
- [[_COMMUNITY_Community 22|Community 22]]
- [[_COMMUNITY_Community 23|Community 23]]
- [[_COMMUNITY_Community 24|Community 24]]
- [[_COMMUNITY_Community 25|Community 25]]
- [[_COMMUNITY_Community 26|Community 26]]
- [[_COMMUNITY_Community 27|Community 27]]

## God Nodes (most connected - your core abstractions)
1. `_classify()` - 30 edges
2. `_symbol_key()` - 30 edges
3. `_cached_or_404()` - 29 edges
4. `_plain()` - 23 edges
5. `_provider_is_blocked()` - 22 edges
6. `_safe_float()` - 22 edges
7. `_is_rate_limited()` - 21 edges
8. `_block_provider()` - 20 edges
9. `get_company_news()` - 19 edges
10. `_is_invalid_ticker()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `_SafeJSONResponse` --uses--> `UnknownFundCategory`  [INFERRED]
  main.py → openbb_client.py
- `_SafeJSONResponse` --uses--> `CatalogueUnavailable`  [INFERRED]
  main.py → importers/fund_catalogue.py
- `fund_search()` --calls--> `search()`  [INFERRED]
  main.py → importers/fund_catalogue.py
- `fund_search()` --calls--> `load_rows()`  [INFERRED]
  main.py → importers/fund_catalogue.py
- `dividend_yield()` --calls--> `get_dividend_yield()`  [EXTRACTED]
  main.py → openbb_client.py

## Communities (29 total, 0 thin omitted)

### Community 0 - "Redis Cache Layer"
Cohesion: 0.05
Nodes (89): Enum, _Action, _block_provider(), _check_pays_dividend(), _classify(), _df_records(), _forecast_status(), _gbx_to_gbp() (+81 more)

### Community 1 - "OpenBB Dividend Client"
Cohesion: 0.05
Nodes (78): _cached_or_404(), corp_bond_catalogue(), corp_bond_profile(), crypto_ohlcv(), crypto_profile(), crypto_quote(), crypto_search(), _default_dates() (+70 more)

### Community 2 - "FastAPI Endpoints"
Cohesion: 0.05
Nodes (44): get_company_news(), _news_source(), _plain(), Normalize an OpenBB `symbols` cell (comma string or list) to a symbol list., Resolve the news outlet name: prefer `publisher.name`, else the author string., Company news articles, provider-fallback across COMPANY_NEWS_PROVIDERS.      Rec, Normalize an OpenBB `symbols` cell (comma string or list) to a symbol list., Resolve the news outlet name: prefer `publisher.name`, else the author string. (+36 more)

### Community 3 - "Dividend History Flow"
Cohesion: 0.06
Nodes (40): get_bond_ohlcv(), get_crypto_quote(), _ohlcv_row(), _ohlcv_rows(), Round and return a float, or None for NaN/None/non-numeric values., Round and return a float, or None for NaN/None/non-numeric values., Return an int, or None for NaN/None/non-numeric values., Return an int, or None for NaN/None/non-numeric values. (+32 more)

### Community 4 - "Package Init"
Cohesion: 0.06
Nodes (34): _bond_search_from_db(), _crypto_search_row(), get_crypto_profile(), _provider_has_key(), Search savings-bond emissions by symbol prefix or name substring (D79 19.7)., Search savings-bond emissions by symbol prefix or name substring (D79 19.7)., Search savings-bond emissions in Postgres (D79 21.3).      Matches every emissio, Search savings-bond emissions by symbol prefix or name substring (D79 19.7). (+26 more)

### Community 5 - "Community 5"
Cohesion: 0.08
Nodes (24): _df_single_long_records(), get_bond_quote(), get_mda(), Management Discussion & Analysis section from the latest SEC 10-K/10-Q (SEC-only, Management Discussion & Analysis section from the latest SEC 10-K/10-Q (SEC-only, Management Discussion & Analysis section from the latest SEC 10-K/10-Q (SEC-only, Management Discussion & Analysis section from the latest SEC 10-K/10-Q (SEC-only, Return the single record from an OpenBB to_df() result.      Most OpenBB endpoin (+16 more)

### Community 6 - "Community 6"
Cohesion: 0.09
Nodes (23): _attach_dividend_currency(), _is_pence_currency(), _needs_gbx_normalization(), Record a resolved currency in the bounded currency cache., Record a resolved currency in the bounded currency cache., True for pence-denominated currency labels.      OpenBB/yfinance labels LSE penc, Record a resolved currency in the bounded currency cache., True for pence-denominated currency labels.      OpenBB/yfinance labels LSE penc (+15 more)

### Community 7 - "Community 7"
Cohesion: 0.1
Nodes (22): _analizy_currency(), get_fund_category_history(), Management Discussion & Analysis section from the latest SEC 10-K/10-Q (SEC-only, Pick the non-empty price series from an analizy.pl quotation payload.      Selec, Currency declared by the source, preferring the series' own value., NAV history for one Polish fund category, as [{"date", "close"}, ...].      `cod, The category code does not exist upstream (analizy.pl answered 404).      Distin, Pick the non-empty price series from an analizy.pl quotation payload.      Selec (+14 more)

### Community 8 - "Community 8"
Cohesion: 0.1
Nodes (21): Exception, _base_fund_code(), CatalogueUnavailable, load_rows(), Analizy.pl fund-category catalogue (plan §78).  Unlike every other catalogue her, ``ING01W`` -> ``ING01``; ``ING01`` -> ``ING01`` (already a fund).      Trailing, ``ING01W`` -> ``ING01``; ``ING01`` -> ``ING01`` (already a fund).      Trailing, Case-insensitive match on code, alias or name. Empty query -> [].      Substring (+13 more)

### Community 9 - "Community 9"
Cohesion: 0.09
Nodes (17): JSONResponse, Redis access for openst.  Every read and write degrades to a miss/None instead o, True when Redis is reachable. Used by the readiness probe, not /health., RedisCache, JSONResponse that serializes NaN/Inf floats as null instead of crashing.      De, Readiness — is this pod able to serve traffic usefully?      Fails on Redis. Wit, Readiness — is this pod able to serve traffic usefully?      Fails on Redis. Wit, Readiness — is this pod able to serve traffic usefully?      Fails on Redis. Wit (+9 more)

### Community 10 - "Community 10"
Cohesion: 0.1
Nodes (21): get_institutional_ownership(), get_logo(), SEC Form 13F institutional holdings (filed quarterly by $100M+ AUM managers)., SEC Form 13F institutional holdings (filed quarterly by $100M+ AUM managers)., Resolve a logo URL for the ticker via the D34 chain.      1. FMP keyless CDN (im, SEC Form 13F institutional holdings (filed quarterly by $100M+ AUM managers)., SEC Form 13F institutional holdings (filed quarterly by $100M+ AUM managers)., Resolve a logo URL for the ticker via the D34 chain.      1. FMP keyless CDN (im (+13 more)

### Community 11 - "Community 11"
Cohesion: 0.14
Nodes (19): _archive_catalogue(), configure_logging(), _db_symbols(), fetch_json(), main(), parse_archive_catalogue(), parse_offer_series(), Savings-bond series importer (D79 19.4) — obligacjeskarbowe.pl -> openst.bond_se (+11 more)

### Community 12 - "Community 12"
Cohesion: 0.1
Nodes (20): _bond_profile_from_db(), get_bond_profile(), get_corp_bond_profile(), Profile metadata for a Catalyst corporate bond (D80 25.3).      Routed through t, Issue parameters for a known savings-bond emission (D79 19.7).      Calls ``obb., Read a bond emission's 10-column row from Postgres (D79 21.3).      Returns ``No, Issue parameters for a known savings-bond emission (D79 19.7).      DB-first: re, Read a bond emission's 10-column row from Postgres (D79 21.3).      Returns ``No (+12 more)

### Community 13 - "Community 13"
Cohesion: 0.13
Nodes (20): _extract_margin(), _norm(), parse_detail_list(), parse_emission(), Normalise whitespace (incl. ``&nbsp;``) in an HTML text fragment., Extract the ``product-details__list`` rows into a ``{label: value}`` map.      L, Extract the ``product-details__list`` rows into a ``{label: value}`` map.      L, Extract the ``product-details__list`` rows into a ``{label: value}`` map.      L (+12 more)

### Community 14 - "Community 14"
Cohesion: 0.15
Nodes (16): diff_report(), enabled(), object_census(), §73 — heap introspection for the openst memory leak.  Both replicas were OOMKill, Counts of the container types a leak would actually accumulate in.      Called o, The payload behind ``GET /__mem``.      Deliberately cheap enough to poll. ``rss, Largest growth between two :func:`snapshot` results.      This is the call that, True when heap tracing is running (i.e. ``MEM_DEBUG=1`` at boot). (+8 more)

### Community 15 - "Community 15"
Cohesion: 0.17
Nodes (15): build_url(), CpiFetchError, fetch_cpi(), main(), parse_cpi_rows(), CPI importer (D79 19.3) — obligacje.pl 12m inflation -> openst.cpi_12m.  Data so, Fetch (+ possibly insert) CPI data for a mode; returns a summary dict., Raised when obligacje.pl returns a non-200 or a page with no CPI rows. (+7 more)

### Community 16 - "Community 16"
Cohesion: 0.19
Nodes (14): _cell_text(), configure_logging(), fetch_catalogue(), main(), parse_catalogue_page(), Catalyst corporate-bond catalogue importer (D80 25.3).  Data source: ``https://o, Render parsed catalogue rows as the tickerref-sync CSV.      ``asset_type`` is p, Fetch (and parse) the whole listed-bond catalogue.      The page is server-compl (+6 more)

### Community 17 - "Community 17"
Cohesion: 0.16
Nodes (14): parse_archive_codes(), Emission ``(series_code, symbol)`` pairs from the ``/listy-emisyjne/`` selector., Emission ``(series_code, symbol, url_id)`` triples from the ``/listy-emisyjne/``, Emission ``(series_code, symbol, url_id)`` triples from the ``/listy-emisyjne/``, Fetch (and, with a DB, insert) emissions for a mode; returns a summary dict., Fetch (and, with a DB, insert) emissions for a mode; returns a summary dict., Fetch (and, with a DB, insert) emissions for a mode; returns a summary dict., Insert emissions into ``openst.bond_series``, ignoring duplicate symbols.      E (+6 more)

### Community 18 - "Community 18"
Cohesion: 0.17
Nodes (12): BondFetchError, fetch_page(), Raised when obligacjeskarbowe.pl returns a non-200 for a fetch., Raised when obligacjeskarbowe.pl returns a non-200 for a fetch., Raised when obligacjeskarbowe.pl returns a non-200 for a fetch., Raised when obligacjeskarbowe.pl returns a non-200 for a fetch., Raised when obligacjeskarbowe.pl returns a non-200 for a fetch., GET a page (following redirects); raise :class:`BondFetchError` on a non-200. (+4 more)

### Community 19 - "Community 19"
Cohesion: 0.18
Nodes (11): _dec(), _extract_fee(), Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal., Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal., Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal., Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal., Redemption fee ``b``: the *last* "opłata wynosi X zł" (current schedule),     fa, Redemption fee ``b``: the *last* "opłata wynosi X zł" (current schedule),     fa (+3 more)

### Community 20 - "Community 20"
Cohesion: 0.18
Nodes (11): add_months(), _page_text(), Whole-page text with scripts/styles stripped and whitespace normalised., Whole-page text with scripts/styles stripped and whitespace normalised., Whole-page text with scripts/styles stripped and whitespace normalised., Whole-page text with scripts/styles stripped and whitespace normalised., Whole-page text with scripts/styles stripped and whitespace normalised., Calendar-add whole months, clamping the day to the target month's last day. (+3 more)

### Community 21 - "Community 21"
Cohesion: 0.33
Nodes (8): database_url(), _ensure_journal(), get_conn(), migrate(), _pending(), Thin Postgres access for openst (D79 — retail savings bonds).  Reads ``DATABASE_, Open a plain psycopg2 connection. Requires ``DATABASE_URL`` to be set., Apply pending migrations from ``migrations/``, journaling each exactly once.

### Community 22 - "Community 22"
Cohesion: 0.4
Nodes (5): dumps(), json_safe(), JSON serialization that never emits invalid JSON and never corrupts strings.  pa, Return ``value`` with every non-finite float replaced by ``None``.      Recurses, Serialize to a JSON string that is always parseable.      ``default=str`` keeps

### Community 23 - "Community 23"
Cohesion: 0.33
Nodes (6): _parse_pl_date(), Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal., Parse the first ``DD.MM.YYYY`` date in a fragment (Polish format)., Parse the first ``DD.MM.YYYY`` date in a fragment (Polish format)., Parse the first ``DD.MM.YYYY`` date in a fragment (Polish format)., Parse the first ``DD.MM.YYYY`` date in a fragment (Polish format).

### Community 24 - "Community 24"
Cohesion: 0.33
Nodes (6): _classify_rate(), Map the "Oprocentowanie" prose to a ``rate_rule`` value., Map the "Oprocentowanie" prose to a ``rate_rule`` value., Map the "Oprocentowanie" prose to a ``rate_rule`` value., Map the "Oprocentowanie" prose to a ``rate_rule`` value., Map the "Oprocentowanie" prose to a ``rate_rule`` value.

### Community 25 - "Community 25"
Cohesion: 0.5
Nodes (4): _ensure_otel(), OpenTelemetry bootstrap for openst (D56).  Sets up the Prometheus metric pipelin, One MeterProvider per process, shared by every app instance.      The global OTe, setup_otel()

### Community 26 - "Community 26"
Cohesion: 0.4
Nodes (5): parse_offer_emissions(), Per-emission path URLs (``/oferta-obligacji/{slug}/{symbol}/``) listed on     th, Per-emission path URLs (``/oferta-obligacji/{slug}/{symbol}/``) listed on     th, Per-emission path URLs (``/oferta-obligacji/{slug}/{symbol}/``) listed on     th, Per-emission path URLs (``/oferta-obligacji/{slug}/{symbol}/``) listed on     th

### Community 27 - "Community 27"
Cohesion: 0.4
Nodes (5): Drop tags / entities-ish whitespace from an HTML fragment and normalise it., Drop tags / entities-ish whitespace from an HTML fragment and normalise it., Drop tags / entities-ish whitespace from an HTML fragment and normalise it., Drop tags / entities-ish whitespace from an HTML fragment and normalise it., _strip_tags()

## Knowledge Gaps
- **395 isolated node(s):** `Record a ticker in the bounded dividend cache.`, `Decide what a provider-walk loop does about an exception, and log it once.`, `Return True if ticker has any dividend history across all providers.`, `Record a resolved currency in the bounded currency cache.`, `Provider-declared currency for `ticker`, or None if it can't be determined.` (+390 more)
  These have ≤1 connection - possible missing edges or undocumented components.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `_merged_dividend_calendar()` connect `Redis Cache Layer` to `Community 11`?**
  _High betweenness centrality (0.270) - this node is a cross-community bridge._
- **Why does `_run_archive()` connect `Community 11` to `Community 17`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Why does `RedisCache` connect `Community 9` to `Community 11`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._
- **What connects `Record a ticker in the bounded dividend cache.`, `Decide what a provider-walk loop does about an exception, and log it once.`, `Return True if ticker has any dividend history across all providers.` to the rest of the system?**
  _395 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Redis Cache Layer` be split into smaller, more focused modules?**
  _Cohesion score 0.05 - nodes in this community are weakly interconnected._
- **Should `OpenBB Dividend Client` be split into smaller, more focused modules?**
  _Cohesion score 0.05 - nodes in this community are weakly interconnected._
- **Should `FastAPI Endpoints` be split into smaller, more focused modules?**
  _Cohesion score 0.05 - nodes in this community are weakly interconnected._