# -*- coding: utf-8 -*-
"""
Datasette Store Plugin for Calibre.
Searches a Datasette-powered book database and downloads books.
"""

import json
from contextlib import closing
from urllib.parse import urlencode, quote

from calibre import browser
from calibre.gui2.store import StorePlugin
from calibre.gui2.store.search_result import SearchResult
from calibre.gui2.store.basic_config import BasicStoreConfig
from calibre.gui2.store.web_store_dialog import WebStoreDialog

from .constants import (
    DEFAULT_SERVER,
    DATABASE_NAME,
    RESULTS_PER_PAGE,
    FILE_FORMATS,
)


class DatasetteStore(BasicStoreConfig, StorePlugin):
    """
    Calibre Store plugin that searches a Datasette-powered library.
    """

    def search(self, query, max_results=25, timeout=60):
        """
        Search for books matching the query.

        Args:
            query: Search query string (may be bytes or str)
            max_results: Maximum number of results to return
            timeout: Request timeout in seconds

        Yields:
            SearchResult objects
        """
        # Ensure query is a string (Calibre may pass bytes)
        if isinstance(query, bytes):
            query = query.decode('utf-8')

        server = self.config.get('server', DEFAULT_SERVER).rstrip('/')
        search_field = self.config.get('search_field', 'any')
        language = self.config.get('language', '')
        sort_by = self.config.get('sort_by', 'title')
        file_formats = self.config.get('file_formats', [])

        # Build the SQL query
        sql = self._build_search_query(query, search_field, language, sort_by,
                                        file_formats, max_results)

        # Construct the URL
        url = f"{server}/{DATABASE_NAME}.json?sql={quote(sql)}"

        br = browser()

        try:
            with closing(br.open(url, timeout=timeout)) as response:
                raw_data = response.read()
                data = json.loads(raw_data)

                # Datasette returns {rows: [[...], [...]], columns: [...]}
                rows = data.get('rows', [])
                columns = data.get('columns', [])

                for idx, row in enumerate(rows):
                    if idx >= max_results:
                        break

                    # Convert row array to dict using columns
                    row_dict = dict(zip(columns, row))
                    result = self._parse_result(row_dict, server)
                    if result:
                        yield result

        except Exception as e:
            raise Exception(f"Search failed: {str(e)}")

    def _build_search_query(self, query, search_field, language, sort_by,
                            file_formats, limit):
        """
        Build the SQL query for searching books.

        Args:
            query: Search term
            search_field: Field to search in (title, author, any, etc.)
            language: Language filter
            sort_by: Sort order
            file_formats: List of formats to filter by
            limit: Maximum results

        Returns:
            SQL query string
        """
        # Escape single quotes in query
        safe_query = query.replace("'", "''")

        # Base SELECT
        select_clause = """
SELECT DISTINCT
  summary.uuid,
  summary.cover,
  summary.title,
  summary.authors,
  summary.year,
  summary.series,
  summary.language,
  summary.links,
  summary.publisher,
  summary.tags,
  summary.identifiers,
  summary.formats
FROM summary
"""

        where_clauses = []
        join_clause = ""

        # Build WHERE clause based on search field
        if search_field == 'title':
            where_clauses.append(f"summary.title LIKE '%{safe_query}%'")
        elif search_field == 'author':
            join_clause = ", json_each(summary.authors)"
            where_clauses.append(f"json_each.value LIKE '%{safe_query}%'")
        elif search_field == 'series':
            where_clauses.append(f"summary.series LIKE '%{safe_query}%'")
        elif search_field == 'publisher':
            where_clauses.append(f"summary.publisher LIKE '%{safe_query}%'")
        elif search_field == 'identifier':
            # Search in identifiers JSON
            where_clauses.append(f"summary.identifiers LIKE '%{safe_query}%'")
        else:  # 'any' - search across multiple fields
            any_conditions = [
                f"summary.title LIKE '%{safe_query}%'",
                f"summary.series LIKE '%{safe_query}%'",
                f"summary.publisher LIKE '%{safe_query}%'",
                f"summary.identifiers LIKE '%{safe_query}%'",
            ]
            # For author search in 'any' mode, we use a subquery
            any_conditions.append(
                f"EXISTS (SELECT 1 FROM json_each(summary.authors) WHERE json_each.value LIKE '%{safe_query}%')"
            )
            where_clauses.append(f"({' OR '.join(any_conditions)})")

        # Language filter
        if language:
            where_clauses.append(f"summary.language = '{language}'")

        # Format filter - check if any of the requested formats exist
        if file_formats:
            format_conditions = []
            for fmt in file_formats:
                format_conditions.append(f"summary.formats LIKE '%{fmt}%'")
            where_clauses.append(f"({' OR '.join(format_conditions)})")

        # Construct full query
        sql = select_clause + join_clause

        if where_clauses:
            sql += " WHERE " + " AND ".join(where_clauses)

        # Sort
        if sort_by:
            sql += f" ORDER BY {sort_by}"

        # Limit
        sql += f" LIMIT {limit + 1}"  # +1 to detect if there are more results

        return sql

    def _parse_result(self, row, server):
        """
        Parse a database row into a SearchResult.

        Args:
            row: Dictionary from JSON response
            server: Server base URL

        Returns:
            SearchResult object or None
        """
        try:
            result = SearchResult()

            # UUID is the unique identifier
            result.detail_item = row.get('uuid', '')

            # Title - stored as JSON: {"href": "...", "label": "Title"}
            title_data = row.get('title', '')
            if isinstance(title_data, str):
                try:
                    title_obj = json.loads(title_data)
                    result.title = title_obj.get('label', 'Unknown Title')
                except (json.JSONDecodeError, TypeError):
                    result.title = title_data if title_data else 'Unknown Title'
            elif isinstance(title_data, dict):
                result.title = title_data.get('label', 'Unknown Title')
            else:
                result.title = 'Unknown Title'

            # Authors - stored as JSON array string: ["Author Name"]
            authors = row.get('authors', [])
            if isinstance(authors, str):
                try:
                    authors = json.loads(authors)
                except (json.JSONDecodeError, TypeError):
                    authors = [authors] if authors else []
            if isinstance(authors, list):
                result.author = ', '.join(str(a) for a in authors if a)
            else:
                result.author = str(authors) if authors else 'Unknown Author'

            # Cover URL - stored as JSON: {"img_src": "...", "width": 90}
            cover_data = row.get('cover', '')
            if isinstance(cover_data, str):
                try:
                    cover_obj = json.loads(cover_data)
                    result.cover_url = cover_obj.get('img_src', '')
                except (json.JSONDecodeError, TypeError):
                    if cover_data.startswith('http'):
                        result.cover_url = cover_data
            elif isinstance(cover_data, dict):
                result.cover_url = cover_data.get('img_src', '')

            # Formats - stored as JSON array string: ["epub", "kfx"]
            formats = row.get('formats', [])
            if isinstance(formats, str):
                try:
                    formats = json.loads(formats)
                except (json.JSONDecodeError, TypeError):
                    formats = [formats] if formats else []
            if isinstance(formats, list):
                result.formats = ' '.join(str(f).upper() for f in formats if f)
            else:
                result.formats = str(formats).upper() if formats else ''

            # Price - free
            result.price = '$0.00'

            # DRM - none
            result.drm = SearchResult.DRM_UNLOCKED

            # Store additional data for later use
            result.store_name = 'Datasette Library'

            # Store the links and other metadata in the result for download
            result._datasette_data = row

            return result

        except Exception:
            return None

    def get_details(self, search_result, timeout=60):
        """
        Get download details for a search result.

        Args:
            search_result: SearchResult object from search()
            timeout: Request timeout

        Returns:
            True if successful
        """
        # Get the stored data
        row_data = getattr(search_result, '_datasette_data', None)

        if not row_data:
            # Need to fetch the data again
            server = self.config.get('server', DEFAULT_SERVER).rstrip('/')
            uuid = search_result.detail_item

            sql = f"SELECT links, formats FROM summary WHERE uuid = '{uuid}'"
            url = f"{server}/{DATABASE_NAME}.json?sql={quote(sql)}"

            br = browser()
            try:
                with closing(br.open(url, timeout=timeout)) as response:
                    raw_data = response.read()
                    data = json.loads(raw_data)
                    # Datasette returns {rows: [[...]], columns: [...]}
                    rows = data.get('rows', [])
                    columns = data.get('columns', [])
                    if rows:
                        row_data = dict(zip(columns, rows[0]))
            except Exception:
                return False

        if not row_data:
            return False

        # Parse links
        links = row_data.get('links', [])
        if isinstance(links, str):
            try:
                links = json.loads(links)
            except (json.JSONDecodeError, TypeError):
                links = []

        formats = row_data.get('formats', [])
        if isinstance(formats, str):
            try:
                formats = json.loads(formats)
            except (json.JSONDecodeError, TypeError):
                formats = []

        # Build downloads dict
        # Links format: [{"href": "http://...", "label": "epub (576.1 kB)"}]
        downloads = {}

        if isinstance(links, dict):
            # Format: {"epub": "url", "pdf": "url"}
            for fmt, url in links.items():
                if url:
                    downloads[fmt.upper()] = url
        elif isinstance(links, list):
            for item in links:
                if isinstance(item, dict):
                    # Format: [{"href": "...", "label": "epub (576.1 kB)"}]
                    url = item.get('href', item.get('url', item.get('link', '')))
                    label = item.get('label', '')
                    # Extract format from label like "epub (576.1 kB)" -> "epub"
                    if label:
                        fmt = label.split()[0].upper() if label.split() else 'UNKNOWN'
                    else:
                        fmt = item.get('format', item.get('type', self._detect_format(url)))
                    if url:
                        downloads[fmt] = url
                elif isinstance(item, str):
                    # Just URLs - try to detect format from extension
                    url = item
                    fmt = self._detect_format(url)
                    if url:
                        downloads[fmt] = url
        elif isinstance(links, str):
            # Single URL
            fmt = self._detect_format(links)
            downloads[fmt] = links

        search_result.downloads = downloads
        return True

    def _detect_format(self, url):
        """Detect book format from URL."""
        url_lower = url.lower()
        for fmt in FILE_FORMATS:
            if f'.{fmt}' in url_lower:
                return fmt.upper()
        return 'UNKNOWN'

    def open(self, parent=None, detail_item=None, external=False):
        """
        Open the store or a specific book page.

        Args:
            parent: Parent widget
            detail_item: UUID of book to open, or None for store home
            external: Whether to open in external browser
        """
        server = self.config.get('server', DEFAULT_SERVER).rstrip('/')
        open_external = self.config.get('open_external', False) or external

        if detail_item:
            # Open book detail page
            sql = f"SELECT * FROM summary WHERE uuid = '{detail_item}'"
            url = f"{server}/{DATABASE_NAME}?sql={quote(sql)}"
        else:
            # Open store home
            url = server

        if open_external:
            import webbrowser
            webbrowser.open(url)
        else:
            dialog = WebStoreDialog(self.gui, url, parent, detail_item)
            dialog.setWindowTitle('Datasette Library')
            dialog.exec()

    def create_browser(self):
        """Create a browser instance for making requests."""
        return browser()

    def config_widget(self):
        """Return the configuration widget."""
        from calibre_plugins.store_datasette.config import ConfigWidget
        return ConfigWidget(self)

    def save_settings(self, config_widget):
        """Save settings from the config widget."""
        config_widget.save_settings()


# For compatibility
Store = DatasetteStore
