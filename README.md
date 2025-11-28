# Code String Counter

A Python tool to count lines of code in your project. Supports multiple programming languages and provides detailed statistics.

## Features

- **Multi-language support**: Python, JavaScript, TypeScript, Java, C#, C++, Go, Rust, Ruby, PHP, and many more
- **Detailed statistics**: Counts total lines, code lines, comment lines, and blank lines
- **Language breakdown**: See statistics grouped by programming language
- **Configurable**: Exclude comments, blank lines, or specific directories and files
- **Configuration file**: Use `code_counter.json` to define exclusion patterns with glob support
- **Recursive scanning**: Automatically scans subdirectories

## Installation

No installation required! Just ensure you have Python 3.6+ installed.

## Usage

### Basic Usage

Count lines of code in the current directory:

```bash
python code_counter.py
```

Count lines of code in a specific directory:

```bash
python code_counter.py /path/to/your/project
```

### Options

```bash
# Exclude comment lines from the count
python code_counter.py --exclude-comments

# Exclude blank lines from the count
python code_counter.py --exclude-blank

# Exclude specific file patterns (supports glob, can be used multiple times)
python code_counter.py --exclude "sx12*.h" --exclude "*.min.js"

# Exclude specific folder patterns (supports glob, can be used multiple times)
python code_counter.py --exclude-folder "test*" --exclude-folder "temp"

# Use a custom configuration file
python code_counter.py --config /path/to/config.json
```

### Configuration File

Create a `code_counter.json` file in your project root to define exclusion patterns:

```json
{
  "exclude_folders": [
    "node_modules",
    ".git",
    "__pycache__",
    "test*",
    "temp"
  ],
  "exclude_files": [
    "sx12*.h",
    "*.min.js",
    "*.min.css",
    "*.generated.*"
  ]
}
```

**Pattern Support:**
- Use glob patterns with `*` (matches any characters) and `?` (matches single character)
- Examples:
  - `sx12*.h` - matches files like `sx12abc.h`, `sx12test.h`
  - `*.min.js` - matches all minified JavaScript files
  - `test*` - matches folders like `test`, `tests`, `testing`
  - `*.generated.*` - matches files like `file.generated.js`, `data.generated.py`

The configuration file is automatically loaded if it exists in the current directory or the directory being scanned.

### Example Output

```
======================================================================
CODE STATISTICS REPORT
======================================================================

Total Files: 42
Total Lines: 15234
Code Lines: 10890
Comment Lines: 2340
Blank Lines: 2004

----------------------------------------------------------------------
BY LANGUAGE:
----------------------------------------------------------------------
Language             Files      Code Lines      Total Lines    
----------------------------------------------------------------------
Python               25         6543           8921           
TypeScript           12         3210           4567           
JavaScript           5          1137           1746           
```

## Supported Languages

The tool supports counting code in:

- Python (.py)
- JavaScript (.js, .jsx)
- TypeScript (.ts, .tsx)
- Java (.java)
- C# (.cs)
- C/C++ (.c, .cpp, .h, .hpp)
- Go (.go)
- Rust (.rs)
- Ruby (.rb)
- PHP (.php)
- Swift (.swift)
- Kotlin (.kt)
- Scala (.scala)
- Shell scripts (.sh, .bash, .ps1)
- SQL (.sql)
- Web technologies (.html, .css, .scss, .vue)
- Configuration files (.json, .yaml, .xml, .toml)
- Markdown (.md)

## Excluded by Default

The following directories are automatically excluded (can be customized in `code_counter.json`):
- `node_modules`
- `.git`
- `__pycache__`
- `.venv`, `venv`
- `dist`, `build`
- `.idea`, `.vscode`
- `target`, `bin`, `obj`

You can add additional exclusions using:
- Configuration file (`code_counter.json`)
- Command-line options (`--exclude` for files, `--exclude-folder` for folders)

## Requirements

- Python 3.6 or higher

## License

This project is open source and available for use.

