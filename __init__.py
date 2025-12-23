# -*- coding: utf-8 -*-
from calibre.customize import StoreBase


class DatasetteStore(StoreBase):
    name = 'Datasette Library'
    description = 'Search and download books from a Datasette-powered library.'
    supported_platforms = ['windows', 'osx', 'linux']
    author = 'Custom'
    version = (1, 0, 0)
    minimum_calibre_version = (5, 0, 0)
    formats = ['EPUB', 'MOBI', 'PDF', 'AZW3', 'CBR', 'CBZ', 'FB2', 'DJVU', 'TXT']
    drm_free_only = True
    actual_plugin = 'calibre_plugins.store_datasette.datasette_store:DatasetteStore'

    def customization_help(self, gui=False):
        return 'Configure the Datasette server address and search options.'
