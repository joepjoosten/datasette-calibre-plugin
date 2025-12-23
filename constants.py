# -*- coding: utf-8 -*-
"""
Constants and configuration options for the Datasette Store plugin.
"""

# Default Datasette server address
DEFAULT_SERVER = 'http://85.10.194.198:5001'

# Database name in Datasette
DATABASE_NAME = 'index'

# Results per page
RESULTS_PER_PAGE = 100

# Search fields available for querying
SEARCH_FIELDS = [
    ('title', 'Title'),
    ('author', 'Author'),
    ('series', 'Series'),
    ('publisher', 'Publisher'),
    ('identifier', 'ISBN/Identifier'),
    ('any', 'Any Field'),
]

# Available file formats
FILE_FORMATS = ['epub', 'mobi', 'pdf', 'azw3', 'cbr', 'cbz', 'fb2', 'djvu', 'txt']

# Available languages (common ones)
LANGUAGES = [
    ('', 'Any'),
    ('en', 'English'),
    ('de', 'German'),
    ('fr', 'French'),
    ('es', 'Spanish'),
    ('it', 'Italian'),
    ('pt', 'Portuguese'),
    ('ru', 'Russian'),
    ('zh', 'Chinese'),
    ('ja', 'Japanese'),
    ('ko', 'Korean'),
    ('nl', 'Dutch'),
    ('pl', 'Polish'),
    ('cs', 'Czech'),
    ('sv', 'Swedish'),
    ('da', 'Danish'),
    ('no', 'Norwegian'),
    ('fi', 'Finnish'),
    ('hu', 'Hungarian'),
    ('tr', 'Turkish'),
    ('ar', 'Arabic'),
    ('he', 'Hebrew'),
    ('el', 'Greek'),
    ('uk', 'Ukrainian'),
    ('ro', 'Romanian'),
    ('bg', 'Bulgarian'),
    ('hr', 'Croatian'),
    ('sk', 'Slovak'),
    ('sl', 'Slovenian'),
    ('lt', 'Lithuanian'),
    ('lv', 'Latvian'),
    ('et', 'Estonian'),
]

# Sort options
SORT_OPTIONS = [
    ('title', 'Title'),
    ('year DESC', 'Newest First'),
    ('year ASC', 'Oldest First'),
    ('authors', 'Author'),
]


class SearchConfiguration:
    """Base class for search configuration options."""

    name = ''
    config_option = ''
    options = []

    def __init__(self, widget):
        self.widget = widget

    def to_save(self):
        """Get the current value for saving."""
        return self.widget.currentData() if hasattr(self.widget, 'currentData') else self.widget.currentText()

    def load(self, value):
        """Load a saved value."""
        if hasattr(self.widget, 'setCurrentText'):
            index = self.widget.findData(value)
            if index >= 0:
                self.widget.setCurrentIndex(index)


class CheckboxConfiguration:
    """Configuration for multiple checkbox options."""

    name = ''
    config_option = ''
    options = []

    def __init__(self, checkboxes):
        self.checkboxes = checkboxes  # dict of {value: checkbox_widget}

    def to_save(self):
        """Get list of checked values."""
        return [val for val, cb in self.checkboxes.items() if cb.isChecked()]

    def load(self, values):
        """Load saved values (list of checked items)."""
        if values:
            for val, cb in self.checkboxes.items():
                cb.setChecked(val in values)
