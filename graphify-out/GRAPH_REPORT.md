# Graph Report - openst  (2026-12-15)

## Corpus Check
- 13 files · ~15,964 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 542 nodes · 904 edges · 33 communities
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 12 edges (avg confidence: 0.73)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `926c6335`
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
- [[_COMMUNITY_Community 28|Community 28]]
- [[_COMMUNITY_Community 29|Community 29]]
- [[_COMMUNITY_Community 30|Community 30]]
- [[_COMMUNITY_Community 31|Community 31]]

## God Nodes (most connected - your core abstractions)
1. `_cached_or_404()` - 29 edges
2. `_symbol_key()` - 29 edges
3. `_classify()` - 27 edges
4. `_provider_is_blocked()` - 22 edges
5. `_is_rate_limited()` - 21 edges
6. `_plain()` - 21 edges
7. `_block_provider()` - 20 edges
8. `_safe_float()` - 20 edges
9. `_is_invalid_ticker()` - 18 edges
10. `parse_emission()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `_SafeJSONResponse` --uses--> `UnknownFundCategory`  [INFERRED]
  main.py → openbb_client.py
- `_SafeJSONResponse` --uses--> `CatalogueUnavailable`  [INFERRED]
  main.py → importers/fund_catalogue.py
- `dividend_yield()` --calls--> `get_dividend_yield()`  [EXTRACTED]
  main.py → openbb_client.py
- `price_history()` --calls--> `get_price_history()`  [EXTRACTED]
  main.py → openbb_client.py
- `dividend_history()` --calls--> `get_dividend_history()`  [EXTRACTED]
  main.py → openbb_client.py

## Communities (33 total, 0 thin omitted)

### Community 0 - "Redis Cache Layer"
Cohesion: 0.06
Nodes (66): _cached_or_404(), corp_bond_catalogue(), corp_bond_profile(), crypto_ohlcv(), crypto_profile(), crypto_quote(), crypto_search(), _default_dates() (+58 more)

### Community 1 - "OpenBB Dividend Client"
Cohesion: 0.06
Nodes (50): _archive_catalogue(), BondFetchError, configure_logging(), _db_symbols(), fetch_json(), fetch_page(), main(), parse_archive_catalogue() (+42 more)

### Community 2 - "FastAPI Endpoints"
Cohesion: 0.06
Nodes (37): get_company_news(), _news_source(), _plain(), Normalize an OpenBB `symbols` cell (comma string or list) to a symbol list., Resolve the news outlet name: prefer `publisher.name`, else the author string., Company news articles, provider-fallback across COMPANY_NEWS_PROVIDERS.      Rec, Normalize an OpenBB `symbols` cell (comma string or list) to a symbol list., Resolve the news outlet name: prefer `publisher.name`, else the author string. (+29 more)

### Community 3 - "Dividend History Flow"
Cohesion: 0.06
Nodes (32): _bond_profile_from_db(), get_bond_profile(), get_corp_bond_profile(), get_institutional_ownership(), get_logo(), SEC Form 13F institutional holdings (filed quarterly by $100M+ AUM managers)., SEC Form 13F institutional holdings (filed quarterly by $100M+ AUM managers)., Resolve a logo URL for the ticker via the D34 chain.      1. FMP keyless CDN (im (+24 more)

### Community 4 - "Package Init"
Cohesion: 0.08
Nodes (26): _analizy_currency(), get_fund_category_history(), _is_pence_currency(), _needs_gbx_normalization(), The category code does not exist upstream (analizy.pl answered 404).      Distin, Pick the non-empty price series from an analizy.pl quotation payload.      Selec, Currency declared by the source, preferring the series' own value., NAV history for one Polish fund category, as [{"date", "close"}, ...].      `cod (+18 more)

### Community 5 - "Community 5"
Cohesion: 0.1
Nodes (23): Exception, _base_fund_code(), CatalogueUnavailable, load_rows(), Analizy.pl fund-category catalogue (plan §78).  Unlike every other catalogue her, ``ING01W`` -> ``ING01``; ``ING01`` -> ``ING01`` (already a fund).      Trailing, ``ING01W`` -> ``ING01``; ``ING01`` -> ``ING01`` (already a fund).      Trailing, Case-insensitive match on code, alias or name. Empty query -> [].      Substring (+15 more)

### Community 6 - "Community 6"
Cohesion: 0.09
Nodes (23): _df_single_long_records(), get_crypto_profile(), get_mda(), Management Discussion & Analysis section from the latest SEC 10-K/10-Q (SEC-only, Management Discussion & Analysis section from the latest SEC 10-K/10-Q (SEC-only, Management Discussion & Analysis section from the latest SEC 10-K/10-Q (SEC-only, Return the single record from an OpenBB to_df() result.      Most OpenBB endpoin, Return the single record from an OpenBB to_df() result.      Most OpenBB endpoin (+15 more)

### Community 7 - "Community 7"
Cohesion: 0.19
Nodes (21): _block_provider(), _classify(), _df_records(), get_calendar(), get_crypto_search(), get_fundamentals(), get_historical_splits(), _is_rate_limited() (+13 more)

### Community 8 - "Community 8"
Cohesion: 0.1
Nodes (15): JSONResponse, Redis access for openst.  Every read and write degrades to a miss/None instead o, True when Redis is reachable. Used by the readiness probe, not /health., RedisCache, Readiness — is this pod able to serve traffic usefully?      Fails on Redis. Wit, Readiness — is this pod able to serve traffic usefully?      Fails on Redis. Wit, JSONResponse that serializes NaN/Inf floats as null instead of crashing., JSONResponse that serializes NaN/Inf floats as null instead of crashing. (+7 more)

### Community 9 - "Community 9"
Cohesion: 0.12
Nodes (17): get_bond_ohlcv(), get_bond_quote(), Return an int, or None for NaN/None/non-numeric values., Return an int, or None for NaN/None/non-numeric values., Return an int, or None for NaN/None/non-numeric values., Return an int, or None for NaN/None/non-numeric values., Return an int, or None for NaN/None/non-numeric values., Return an int, or None for NaN/None/non-numeric values. (+9 more)

### Community 10 - "Community 10"
Cohesion: 0.15
Nodes (16): diff_report(), enabled(), object_census(), §73 — heap introspection for the openst memory leak.  Both replicas were OOMKill, Counts of the container types a leak would actually accumulate in.      Called o, The payload behind ``GET /__mem``.      Deliberately cheap enough to poll. ``rss, Largest growth between two :func:`snapshot` results.      This is the call that, True when heap tracing is running (i.e. ``MEM_DEBUG=1`` at boot). (+8 more)

### Community 11 - "Community 11"
Cohesion: 0.17
Nodes (15): build_url(), CpiFetchError, fetch_cpi(), main(), parse_cpi_rows(), CPI importer (D79 19.3) — obligacje.pl 12m inflation -> openst.cpi_12m.  Data so, Fetch (+ possibly insert) CPI data for a mode; returns a summary dict., Raised when obligacje.pl returns a non-200 or a page with no CPI rows. (+7 more)

### Community 12 - "Community 12"
Cohesion: 0.15
Nodes (15): _attach_dividend_currency(), _forecast_status(), get_dividend_history(), _normalise_dividend_df(), Round and return a float, or None for NaN/None/non-numeric values., Round and return a float, or None for NaN/None/non-numeric values., Round and return a float, or None for NaN/None/non-numeric values., Round and return a float, or None for NaN/None/non-numeric values. (+7 more)

### Community 13 - "Community 13"
Cohesion: 0.19
Nodes (14): _cell_text(), configure_logging(), fetch_catalogue(), main(), parse_catalogue_page(), Catalyst corporate-bond catalogue importer (D80 25.3).  Data source: ``https://o, Render parsed catalogue rows as the tickerref-sync CSV.      ``asset_type`` is p, Fetch (and parse) the whole listed-bond catalogue.      The page is server-compl (+6 more)

### Community 14 - "Community 14"
Cohesion: 0.17
Nodes (13): _check_pays_dividend(), get_dividend_yield(), Return True if ticker has any dividend history across all providers., Return True if ticker has any dividend history across all providers., Return True if ticker has any dividend history across all providers., Record a ticker in the bounded dividend cache., Record a ticker in the bounded dividend cache., Return True if ticker has any dividend history across all providers. (+5 more)

### Community 15 - "Community 15"
Cohesion: 0.19
Nodes (13): _extract_margin(), parse_emission(), Extract the ``product-details__list`` rows into a ``{label: value}`` map.      L, First value whose normalised label starts with ``prefix`` (ASCII-safe)., First value whose normalised label starts with ``prefix`` (ASCII-safe)., Pull the rate/margin percentage out of the "Oprocentowanie" prose.      * cpi-li, Pull the rate/margin percentage out of the "Oprocentowanie" prose.      * cpi-li, First value whose normalised label starts with ``prefix`` (ASCII-safe). (+5 more)

### Community 16 - "Community 16"
Cohesion: 0.18
Nodes (11): _bond_search_from_db(), Search savings-bond emissions by symbol prefix or name substring (D79 19.7)., Search savings-bond emissions by symbol prefix or name substring (D79 19.7)., Search savings-bond emissions in Postgres (D79 21.3).      Matches every emissio, Crypto providers requiring a key are only tried when the key is set., Search savings-bond emissions in Postgres (D79 21.3).      Matches every emissio, Search savings-bond emissions by symbol prefix or name substring (D79 19.7)., Search savings-bond emissions in Postgres (D79 21.3).      Matches every emissio (+3 more)

### Community 17 - "Community 17"
Cohesion: 0.18
Nodes (11): _dec(), _extract_fee(), Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal., Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal., Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal., Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal., Redemption fee ``b``: the *last* "opłata wynosi X zł" (current schedule),     fa, Redemption fee ``b``: the *last* "opłata wynosi X zł" (current schedule),     fa (+3 more)

### Community 18 - "Community 18"
Cohesion: 0.22
Nodes (10): get_crypto_quote(), _ohlcv_row(), _ohlcv_rows(), Build one OHLCV record, or None when the bar has no usable close.      open/high, Build OHLCV records from a frame, dropping bars with no usable close., Build one OHLCV record, or None when the bar has no usable close.      open/high, Build one OHLCV record, or None when the bar has no usable close.      open/high, Build OHLCV records from a frame, dropping bars with no usable close. (+2 more)

### Community 19 - "Community 19"
Cohesion: 0.2
Nodes (10): _crypto_search_row(), get_crypto_ohlcv(), _provider_has_key(), Crypto providers requiring a key are only tried when the key is set., Crypto providers requiring a key are only tried when the key is set., Crypto providers requiring a key are only tried when the key is set., The one crypto-search row that is exactly ``pair``, or ``None``.      The search, Crypto providers requiring a key are only tried when the key is set. (+2 more)

### Community 20 - "Community 20"
Cohesion: 0.2
Nodes (10): parse_detail_list(), Drop tags / entities-ish whitespace from an HTML fragment and normalise it., Drop tags / entities-ish whitespace from an HTML fragment and normalise it., Drop tags / entities-ish whitespace from an HTML fragment and normalise it., Drop tags / entities-ish whitespace from an HTML fragment and normalise it., Extract the ``product-details__list`` rows into a ``{label: value}`` map.      L, Extract the ``product-details__list`` rows into a ``{label: value}`` map.      L, Extract the ``product-details__list`` rows into a ``{label: value}`` map.      L (+2 more)

### Community 21 - "Community 21"
Cohesion: 0.22
Nodes (9): get_filings(), SEC EDGAR filing index (10-K, 10-Q, 8-K, etc.) with access URLs., SEC EDGAR filing index (10-K, 10-Q, 8-K, etc.) with access URLs., SEC EDGAR filing index (10-K, 10-Q, 8-K, etc.) with access URLs., SEC EDGAR filing index (10-K, 10-Q, 8-K, etc.) with access URLs., SEC EDGAR filing index (10-K, 10-Q, 8-K, etc.) with access URLs., SEC EDGAR filing index (10-K, 10-Q, 8-K, etc.) with access URLs., SEC EDGAR filing index (10-K, 10-Q, 8-K, etc.) with access URLs. (+1 more)

### Community 22 - "Community 22"
Cohesion: 0.22
Nodes (9): get_insider_trading(), SEC Form 4 insider transactions (director/officer purchases & sales)., SEC Form 4 insider transactions (director/officer purchases & sales)., SEC Form 4 insider transactions (director/officer purchases & sales)., SEC Form 4 insider transactions (director/officer purchases & sales)., SEC Form 4 insider transactions (director/officer purchases & sales)., SEC Form 4 insider transactions (director/officer purchases & sales)., SEC Form 4 insider transactions (director/officer purchases & sales). (+1 more)

### Community 23 - "Community 23"
Cohesion: 0.33
Nodes (8): database_url(), _ensure_journal(), get_conn(), migrate(), _pending(), Thin Postgres access for openst (D79 — retail savings bonds).  Reads ``DATABASE_, Open a plain psycopg2 connection. Requires ``DATABASE_URL`` to be set., Apply pending migrations from ``migrations/``, journaling each exactly once.

### Community 24 - "Community 24"
Cohesion: 0.43
Nodes (7): Enum, _Action, get_metrics(), get_profile(), get_projections(), get_quote(), _single_record()

### Community 25 - "Community 25"
Cohesion: 0.29
Nodes (7): _norm(), _page_text(), Whole-page text with scripts/styles stripped and whitespace normalised., Whole-page text with scripts/styles stripped and whitespace normalised., Normalise whitespace (incl. ``&nbsp;``) in an HTML text fragment., Whole-page text with scripts/styles stripped and whitespace normalised., Whole-page text with scripts/styles stripped and whitespace normalised.

### Community 26 - "Community 26"
Cohesion: 0.4
Nodes (6): _gbx_to_gbp(), get_ohlcv_history(), get_price_history(), _is_invalid_ticker(), Divide every price field of a pence-denominated row set by 100., Divide every price field of a pence-denominated row set by 100.

### Community 27 - "Community 27"
Cohesion: 0.4
Nodes (5): dumps(), json_safe(), JSON serialization that never emits invalid JSON and never corrupts strings.  pa, Return ``value`` with every non-finite float replaced by ``None``.      Recurses, Serialize to a JSON string that is always parseable.      ``default=str`` keeps

### Community 28 - "Community 28"
Cohesion: 0.33
Nodes (6): add_months(), Whole-page text with scripts/styles stripped and whitespace normalised., Calendar-add whole months, clamping the day to the target month's last day., Calendar-add whole months, clamping the day to the target month's last day., Calendar-add whole months, clamping the day to the target month's last day., Calendar-add whole months, clamping the day to the target month's last day.

### Community 29 - "Community 29"
Cohesion: 0.33
Nodes (6): _classify_rate(), Map the "Oprocentowanie" prose to a ``rate_rule`` value., Map the "Oprocentowanie" prose to a ``rate_rule`` value., Map the "Oprocentowanie" prose to a ``rate_rule`` value., Map the "Oprocentowanie" prose to a ``rate_rule`` value., Map the "Oprocentowanie" prose to a ``rate_rule`` value.

### Community 30 - "Community 30"
Cohesion: 0.33
Nodes (6): _parse_pl_date(), Parse a Polish number (comma decimal, possible "zł"/"%" suffix) as a Decimal., Parse the first ``DD.MM.YYYY`` date in a fragment (Polish format)., Parse the first ``DD.MM.YYYY`` date in a fragment (Polish format)., Parse the first ``DD.MM.YYYY`` date in a fragment (Polish format)., Parse the first ``DD.MM.YYYY`` date in a fragment (Polish format).

### Community 31 - "Community 31"
Cohesion: 0.5
Nodes (4): _ensure_otel(), OpenTelemetry bootstrap for openst (D56).  Sets up the Prometheus metric pipelin, One MeterProvider per process, shared by every app instance.      The global OTe, setup_otel()

## Knowledge Gaps
- **324 isolated node(s):** `Record a ticker in the bounded dividend cache.`, `Decide what a provider-walk loop does about an exception, and log it once.`, `Return True if ticker has any dividend history across all providers.`, `Record a resolved currency in the bounded currency cache.`, `True for pence-denominated currency labels.      OpenBB/yfinance labels LSE penc` (+319 more)
  These have ≤1 connection - possible missing edges or undocumented components.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `_merged_dividend_calendar()` connect `Community 7` to `Community 24`, `OpenBB Dividend Client`?**
  _High betweenness centrality (0.280) - this node is a cross-community bridge._
- **Why does `RedisCache` connect `Community 8` to `OpenBB Dividend Client`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._
- **What connects `Record a ticker in the bounded dividend cache.`, `Decide what a provider-walk loop does about an exception, and log it once.`, `Return True if ticker has any dividend history across all providers.` to the rest of the system?**
  _324 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Redis Cache Layer` be split into smaller, more focused modules?**
  _Cohesion score 0.06 - nodes in this community are weakly interconnected._
- **Should `OpenBB Dividend Client` be split into smaller, more focused modules?**
  _Cohesion score 0.06 - nodes in this community are weakly interconnected._
- **Should `FastAPI Endpoints` be split into smaller, more focused modules?**
  _Cohesion score 0.06 - nodes in this community are weakly interconnected._
- **Should `Dividend History Flow` be split into smaller, more focused modules?**
  _Cohesion score 0.06 - nodes in this community are weakly interconnected._