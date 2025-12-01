# CSS to Blade Asset Converter

A GUI application that converts CSS `url(...)` paths into Laravel Blade `asset()` function calls.

## Description

This tool automates the conversion of CSS url references to Laravel Blade's `asset()` helper function. It's particularly useful when migrating static CSS files to Laravel projects or when you need to batch-convert relative paths to use Blade's asset management system.

### Features

- **GUI Interface**: User-friendly tkinter-based interface
- **File Selection**: Browse and select CSS or Blade template files
- **In-Place Editing**: Option to replace files directly with automatic backups
- **Preview Mode**: See conversions before applying them
- **Smart Path Handling**:
  - Removes relative path prefixes (`../`, `./`, `/`)
  - Skips external URLs (http://, https://, //)
  - Ignores data URIs
- **Conversion Log**: Real-time feedback on conversion progress
- **Batch Processing**: Convert single or multiple files

## How It Works

The application detects all `url(...)` declarations in CSS files and converts them to Blade's `asset()` syntax:

**Before:**

```css
background: url("../images/logo.png");
```

**After:**

```css
background: url("{{ asset("images/logo.png") }}");
```

## Requirements

- Python 3.6+
- tkinter (usually included with Python)

## Usage

1. Run the application:

```bash
python main.py
```

2. Select an input CSS or Blade file
3. Choose output options:
   - **In-Place**: Overwrite the original file (with optional backup)
   - **New File**: Save to a different location
4. Click **Preview** to see conversions before applying
5. Click **Convert** to apply the changes

## Options

- **Replace file in-place**: Modify the original file directly
- **Create backup (.bak)**: Automatically create a backup of the original file

## Supported File Types

- `.css` - CSS files
- `.blade.php` - Laravel Blade template files
- Any text file with CSS url() declarations

## License

MIT
