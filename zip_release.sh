#!/bin/bash
# Build script for the Datasette Calibre plugin
# Creates a .zip file that can be installed in Calibre

PLUGIN_NAME="datasette-store"
VERSION="1.0.0"

# Remove old zip if exists
rm -f "${PLUGIN_NAME}-${VERSION}.zip"

# Create the zip file with all plugin files
zip -r "${PLUGIN_NAME}-${VERSION}.zip" \
    __init__.py \
    datasette_store.py \
    config.py \
    constants.py \
    plugin-import-name-store_datasette.txt \
    -x "*.pyc" -x "__pycache__/*" -x "*.git*"

echo "Created ${PLUGIN_NAME}-${VERSION}.zip"
echo ""
echo "To install:"
echo "  1. Open Calibre"
echo "  2. Go to Preferences > Plugins"
echo "  3. Click 'Load plugin from file'"
echo "  4. Select ${PLUGIN_NAME}-${VERSION}.zip"
echo "  5. Restart Calibre"
