# Datasette Library Store Plugin for Calibre

A Calibre store plugin that searches and downloads books from a Datasette-powered library database.

## Features

- Search books by title, author, series, publisher, or ISBN
- Filter by language and file format
- Sort results by title, year, or author
- Download books directly to Calibre
- Configurable Datasette server address

## Installation

1. Download the latest release `.zip` file
2. Open Calibre
3. Go to **Preferences** > **Plugins**
4. Click **Load plugin from file**
5. Select the downloaded `.zip` file
6. Restart Calibre

## Configuration

After installation, configure the plugin:

1. Go to **Preferences** > **Plugins**
2. Find "Datasette Library" under "Store" plugins
3. Click **Customize plugin**
4. Enter your Datasette server address (e.g., `http://85.10.194.198:5001`)
5. Configure search options as needed

## Usage

1. Open the Calibre store browser (click the "Get books" button or press 'G')
2. Select "Datasette Library" from the store list
3. Enter your search query
4. Browse results and click the download button to add books to your library

## Database Requirements

The Datasette instance must have a `summary` table with the following columns:

- `uuid` - Unique identifier for each book
- `title` - Book title
- `authors` - JSON array of author names
- `cover` - Cover image URL
- `formats` - JSON array of available formats
- `links` - Download links (JSON)
- `year` - Publication year
- `series` - Series name
- `language` - Language code
- `publisher` - Publisher name
- `tags` - Tags (JSON array)
- `identifiers` - ISBN and other identifiers (JSON)

## Building from Source

```bash
./zip_release.sh
```

This creates a `.zip` file that can be installed in Calibre.

## License

MIT License
