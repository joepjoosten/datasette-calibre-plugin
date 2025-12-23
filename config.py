# -*- coding: utf-8 -*-
"""
Configuration widget for the Datasette Store plugin.
"""

try:
    from qt.core import (
        QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
        QLineEdit, QComboBox, QCheckBox, QPushButton, QGridLayout,
        QMessageBox, Qt
    )
except ImportError:
    from PyQt5.Qt import (
        QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
        QLineEdit, QComboBox, QCheckBox, QPushButton, QGridLayout,
        QMessageBox, Qt
    )

from calibre import browser
from calibre.gui2.store.basic_config import BasicStoreConfigWidget

from .constants import (
    DEFAULT_SERVER,
    SEARCH_FIELDS,
    LANGUAGES,
    SORT_OPTIONS,
    FILE_FORMATS,
)


class ConfigWidget(BasicStoreConfigWidget):
    """Configuration widget for Datasette Store plugin."""

    def __init__(self, plugin):
        BasicStoreConfigWidget.__init__(self, plugin)
        self.plugin = plugin

        # Main layout
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignTop)

        # Server Configuration Group
        server_group = QGroupBox('Server Configuration')
        server_layout = QVBoxLayout(server_group)

        # Server URL
        server_row = QHBoxLayout()
        server_row.addWidget(QLabel('Datasette Server:'))
        self.server_edit = QLineEdit()
        self.server_edit.setPlaceholderText(DEFAULT_SERVER)
        server_row.addWidget(self.server_edit)

        # Test connection button
        test_btn = QPushButton('Test Connection')
        test_btn.clicked.connect(self._test_connection)
        server_row.addWidget(test_btn)

        server_layout.addLayout(server_row)
        layout.addWidget(server_group)

        # Search Options Group
        search_group = QGroupBox('Search Options')
        search_layout = QGridLayout(search_group)

        # Search field selector
        search_layout.addWidget(QLabel('Search in:'), 0, 0)
        self.search_field_combo = QComboBox()
        for value, label in SEARCH_FIELDS:
            self.search_field_combo.addItem(label, value)
        search_layout.addWidget(self.search_field_combo, 0, 1)

        # Language selector
        search_layout.addWidget(QLabel('Language:'), 1, 0)
        self.language_combo = QComboBox()
        for value, label in LANGUAGES:
            self.language_combo.addItem(label, value)
        search_layout.addWidget(self.language_combo, 1, 1)

        # Sort selector
        search_layout.addWidget(QLabel('Sort by:'), 2, 0)
        self.sort_combo = QComboBox()
        for value, label in SORT_OPTIONS:
            self.sort_combo.addItem(label, value)
        search_layout.addWidget(self.sort_combo, 2, 1)

        layout.addWidget(search_group)

        # File Format Filters Group
        format_group = QGroupBox('File Format Filters (leave unchecked for all)')
        format_layout = QGridLayout(format_group)

        self.format_checkboxes = {}
        row, col = 0, 0
        for fmt in FILE_FORMATS:
            cb = QCheckBox(fmt.upper())
            self.format_checkboxes[fmt] = cb
            format_layout.addWidget(cb, row, col)
            col += 1
            if col > 3:
                col = 0
                row += 1

        layout.addWidget(format_group)

        # Browser Options Group
        browser_group = QGroupBox('Browser Options')
        browser_layout = QVBoxLayout(browser_group)

        self.external_browser_cb = QCheckBox('Open store in external web browser')
        browser_layout.addWidget(self.external_browser_cb)

        layout.addWidget(browser_group)

        # Spacer
        layout.addStretch()

        # Load saved settings
        self._load_settings()

    def _load_settings(self):
        """Load settings from plugin config."""
        config = self.plugin.config

        # Server
        server = config.get('server', DEFAULT_SERVER)
        self.server_edit.setText(server)

        # Search field
        search_field = config.get('search_field', 'any')
        index = self.search_field_combo.findData(search_field)
        if index >= 0:
            self.search_field_combo.setCurrentIndex(index)

        # Language
        language = config.get('language', '')
        index = self.language_combo.findData(language)
        if index >= 0:
            self.language_combo.setCurrentIndex(index)

        # Sort
        sort_by = config.get('sort_by', 'title')
        index = self.sort_combo.findData(sort_by)
        if index >= 0:
            self.sort_combo.setCurrentIndex(index)

        # File formats
        file_formats = config.get('file_formats', [])
        for fmt, cb in self.format_checkboxes.items():
            cb.setChecked(fmt in file_formats)

        # External browser
        self.external_browser_cb.setChecked(config.get('open_external', False))

    def _test_connection(self):
        """Test connection to the Datasette server."""
        server = self.server_edit.text().strip() or DEFAULT_SERVER
        server = server.rstrip('/')

        try:
            br = browser()
            # Try to fetch the database info
            url = f"{server}/index.json"
            br.open(url, timeout=10)
            QMessageBox.information(
                self,
                'Connection Successful',
                f'Successfully connected to:\n{server}'
            )
        except Exception as e:
            QMessageBox.warning(
                self,
                'Connection Failed',
                f'Failed to connect to:\n{server}\n\nError: {str(e)}'
            )

    def commit(self):
        """Save settings to plugin config."""
        config = self.plugin.config

        # Server
        server = self.server_edit.text().strip() or DEFAULT_SERVER
        config['server'] = server

        # Search field
        config['search_field'] = self.search_field_combo.currentData()

        # Language
        config['language'] = self.language_combo.currentData()

        # Sort
        config['sort_by'] = self.sort_combo.currentData()

        # File formats
        config['file_formats'] = [
            fmt for fmt, cb in self.format_checkboxes.items() if cb.isChecked()
        ]

        # External browser
        config['open_external'] = self.external_browser_cb.isChecked()

        # Save the config
        self.plugin.config = config

        return True
