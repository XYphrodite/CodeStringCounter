# Project Context - Code String Counter

**Last Updated:** 2025-11-28  
**Version:** 1.0.0  
**Language:** Python 3.6+

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Core Components](#core-components)
4. [Configuration System](#configuration-system)
5. [File Structure](#file-structure)
6. [Key Algorithms](#key-algorithms)
7. [Supported Languages](#supported-languages)
8. [Pattern Matching](#pattern-matching)
9. [Usage Patterns](#usage-patterns)
10. [Dependencies](#dependencies)
11. [Extension Points](#extension-points)

---

## Project Overview

**Code String Counter** is a Python command-line tool designed to analyze codebases and provide detailed statistics about lines of code. It supports multiple programming languages, configurable exclusions, and provides both summary and per-language breakdowns.

### Key Features

- **Multi-language support**: 30+ programming languages
- **Detailed statistics**: Total lines, code lines, comment lines, blank lines
- **Language breakdown**: Statistics grouped by programming language
- **Configurable exclusions**: JSON-based configuration with glob pattern support
- **Recursive scanning**: Automatically processes subdirectories
- **Flexible filtering**: Exclude comments, blank lines, specific files/folders

### Use Cases

- Code metrics and analytics
- Project size estimation
- Code review preparation
- Documentation generation
- Build system integration

---

## Architecture

### Design Principles

1. **Single Responsibility**: Each component has a clear, focused purpose
2. **Configuration-Driven**: Exclusion patterns defined in external JSON file
3. **Extensible**: Easy to add new languages or patterns
4. **Non-Intrusive**: Read-only analysis, no code modification

### Component Architecture

```
┌─────────────────────────────────────────┐
│         Command Line Interface          │
│         (argparse + main())             │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      Configuration Loader                │
│      (load_config())                     │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│         CodeCounter Class                │
│  - File processing                      │
│  - Pattern matching                     │
│  - Statistics collection                │
└──────────────┬──────────────────────────┘
               │
       ┌───────┴───────┐
       ▼               ▼
┌─────────────┐  ┌─────────────┐
│ Line Counter│  │  Reporter   │
│ (per file)  │  │ (summary)   │
└─────────────┘  └─────────────┘
```

### Data Flow

1. **Input**: Directory path (default: current directory)
2. **Configuration**: Load `code_counter.json` (if exists)
3. **Scanning**: Recursive directory traversal with exclusion filtering
4. **Processing**: For each file:
   - Check if file should be processed (extension, exclusions)
   - Count lines (total, code, comments, blank)
   - Aggregate statistics by language
5. **Output**: Formatted report with summary and per-language breakdown

---

## Core Components

### CodeCounter Class

**Location:** `code_counter.py`  
**Purpose:** Main orchestrator for code counting operations

#### Key Methods

- `__init__(exclude_comments, exclude_blank, exclude_folders, exclude_files)`
  - Initializes counter with configuration
  - Sets up statistics dictionary

- `count_directory(directory: Path)`
  - Recursively scans directory
  - Filters files and folders based on exclusions
  - Processes each valid file

- `count_lines_in_file(file_path: Path) -> Tuple[int, int, int, int]`
  - Returns: (total_lines, code_lines, comment_lines, blank_lines)
  - Language-aware comment detection
  - Handles encoding errors gracefully

- `should_process_file(file_path: Path) -> bool`
  - Checks file extension against supported languages
  - Applies file exclusion patterns (glob matching)
  - Returns True if file should be counted

- `should_process_folder(folder_name: str, folder_path: Path) -> bool`
  - Applies folder exclusion patterns (glob matching)
  - Supports both name and path-based matching

- `get_summary() -> Dict[str, any]`
  - Aggregates statistics across all languages
  - Returns comprehensive summary dictionary

- `print_report()`
  - Formats and displays statistics report
  - Shows total counts and per-language breakdown

### Configuration Loader

**Function:** `load_config(config_path: Optional[Path]) -> Dict[str, List[str]]`

**Behavior:**
- Looks for `code_counter.json` in current directory (or specified path)
- Falls back to default exclusions if file not found
- Merges defaults with user configuration
- Handles JSON parsing errors gracefully

**Default Exclusions:**
```python
{
    'exclude_folders': [
        'node_modules', '.git', '__pycache__', '.venv', 'venv',
        '.env', 'dist', 'build', '.idea', '.vscode', 'target', 'bin', 'obj'
    ],
    'exclude_files': []
}
```

### Main Entry Point

**Function:** `main()`

**Responsibilities:**
- Parse command-line arguments
- Validate input directory
- Load configuration
- Initialize CodeCounter
- Execute counting
- Display report

---

## Configuration System

### Configuration File Format

**File:** `code_counter.json`  
**Location:** Project root (or specified via `--config`)

**Structure:**
```json
{
  "exclude_folders": [
    "pattern1",
    "pattern2"
  ],
  "exclude_files": [
    "pattern1",
    "pattern2"
  ]
}
```

### Pattern Matching

Uses Python's `fnmatch` module for glob pattern matching:

- `*` - Matches any sequence of characters
- `?` - Matches any single character
- Patterns are case-sensitive on Unix, case-insensitive on Windows

**Examples:**
- `sx12*.h` - Matches `sx12test.h`, `sx12abc.h`, etc.
- `*.min.js` - Matches all minified JavaScript files
- `test*` - Matches folders/files starting with "test"
- `*.generated.*` - Matches files with "generated" in name

### Configuration Priority

1. **Default exclusions** (hardcoded in `load_config()`)
2. **Configuration file** (`code_counter.json`)
3. **Command-line arguments** (`--exclude`, `--exclude-folder`)

Command-line arguments are **appended** to configuration file patterns (not replaced).

---

## File Structure

```
CodeStringCounter/
├── code_counter.py          # Main application (457 lines)
├── code_counter.json         # Configuration file
├── README.md                 # User documentation
├── ProjectContext.md         # This file - technical reference
├── .gitignore               # Git ignore patterns
└── .maks/
    └── English.md            # English language mistakes log
```

### File Descriptions

- **code_counter.py**: Core application logic, ~457 lines
- **code_counter.json**: User-configurable exclusion patterns
- **README.md**: User-facing documentation with examples
- **ProjectContext.md**: Comprehensive technical reference
- **.gitignore**: Standard Python project exclusions

---

## Key Algorithms

### Line Counting Algorithm

```python
For each line in file:
    1. Strip whitespace
    2. If empty → blank_lines++
    3. Else if matches comment pattern → comment_lines++
    4. Else → code_lines++
```

**Comment Detection:**
- Uses regex patterns per language
- Only checks single-line comments (multi-line support defined but not fully implemented)
- Patterns match from start of line (after optional whitespace)

### Directory Traversal

```python
For each directory in tree:
    1. Filter directories using should_process_folder()
    2. For each file in directory:
        a. Check should_process_file()
        b. If valid, count lines
        c. Aggregate by language
```

**Optimization:** Uses `os.walk()` with in-place directory filtering to prevent descending into excluded directories.

### Pattern Matching Algorithm

**File Patterns:**
1. Check filename against patterns using `fnmatch.fnmatch()`
2. If pattern contains path separators, check full path
3. Return False if any pattern matches

**Folder Patterns:**
1. Check folder name against patterns
2. Check full path if pattern contains separators
3. Return False if any pattern matches

---

## Supported Languages

### Language Detection

Languages are detected by file extension (case-insensitive). The mapping is defined in `CodeCounter.SUPPORTED_EXTENSIONS`.

### Complete Language List

| Extension | Language | Comment Pattern |
|-----------|----------|-----------------|
| .py | Python | `#` |
| .js, .jsx | JavaScript | `//` |
| .ts, .tsx | TypeScript | `//` |
| .java | Java | `//` |
| .cs | C# | `//` |
| .cpp, .c, .h, .hpp | C/C++ | `//` |
| .go | Go | `//` |
| .rs | Rust | `//` |
| .rb | Ruby | `#` |
| .php | PHP | `//` |
| .swift | Swift | `//` |
| .kt | Kotlin | `//` |
| .scala | Scala | `//` |
| .clj | Clojure | `;` |
| .sh, .bash | Shell/Bash | `#` |
| .ps1 | PowerShell | `#` |
| .sql | SQL | `--` |
| .html | HTML | N/A |
| .css, .scss, .sass | CSS/SCSS/SASS | `//` (SCSS/SASS) |
| .vue | Vue | `//` |
| .xml | XML | N/A |
| .json | JSON | N/A |
| .yaml, .yml | YAML | N/A |
| .toml | TOML | N/A |
| .md | Markdown | N/A |

**Note:** Languages without comment patterns (HTML, XML, JSON, etc.) will count all non-blank lines as code.

---

## Pattern Matching

### Implementation Details

**Module:** `fnmatch` (Python standard library)

**Function:** `fnmatch.fnmatch(name, pattern)`

**Behavior:**
- Unix shell-style wildcards
- Case sensitivity depends on OS
- Supports `*` and `?` wildcards
- No regex support (use simple patterns)

### Pattern Examples

| Pattern | Matches | Does Not Match |
|---------|---------|----------------|
| `sx12*.h` | `sx12test.h`, `sx12abc.h` | `test_sx12.h`, `sx12.h` (no chars after) |
| `*.min.js` | `app.min.js`, `lib.min.js` | `app.min.js.map` |
| `test*` | `test`, `tests`, `testing` | `mytest`, `tested` |
| `*.generated.*` | `file.generated.js` | `generated.js` |

### Path-Based Matching

Patterns with path separators (`/` or `\`) are matched against full file paths:

- Pattern: `src/test*` matches `src/test_file.py`
- Pattern: `**/generated/*` (not directly supported, use `*generated*`)

---

## Usage Patterns

### Basic Usage

```bash
# Count current directory
python code_counter.py

# Count specific directory
python code_counter.py /path/to/project
```

### With Options

```bash
# Exclude comments from count
python code_counter.py --exclude-comments

# Exclude blank lines
python code_counter.py --exclude-blank

# Exclude specific files (glob patterns)
python code_counter.py --exclude "*.min.js" --exclude "sx12*.h"

# Exclude specific folders
python code_counter.py --exclude-folder "test*" --exclude-folder "temp"

# Use custom config file
python code_counter.py --config /path/to/config.json
```

### Configuration File Usage

1. Create `code_counter.json` in project root
2. Define exclusion patterns
3. Run `python code_counter.py` (config loaded automatically)

### Integration Examples

**CI/CD Pipeline:**
```bash
python code_counter.py --exclude-comments > metrics.txt
```

**Script Integration:**
```python
from code_counter import CodeCounter, load_config
from pathlib import Path

config = load_config()
counter = CodeCounter(exclude_folders=config['exclude_folders'])
counter.count_directory(Path('.'))
summary = counter.get_summary()
print(f"Total code lines: {summary['code_lines']}")
```

---

## Dependencies

### Standard Library Only

The project uses only Python standard library modules:

- `os` - Directory traversal
- `argparse` - Command-line argument parsing
- `json` - Configuration file parsing
- `fnmatch` - Glob pattern matching
- `pathlib` - Path manipulation
- `typing` - Type hints
- `collections` - Defaultdict for statistics
- `re` - Regex for comment detection

### Python Version

**Minimum:** Python 3.6+  
**Recommended:** Python 3.8+

**Why 3.6+?**
- Type hints with `typing` module
- `pathlib` improvements
- f-string support

### No External Dependencies

The project intentionally avoids external dependencies to:
- Reduce installation complexity
- Improve portability
- Minimize security surface area

---

## Extension Points

### Adding New Languages

1. Add extension mapping to `SUPPORTED_EXTENSIONS`:
```python
'.newlang': 'NewLanguage',
```

2. Add comment pattern to `COMMENT_PATTERNS['single_line']`:
```python
'NewLanguage': r'^\s*#',  # or appropriate pattern
```

### Adding New Exclusion Types

1. Extend configuration file structure:
```json
{
  "exclude_folders": [...],
  "exclude_files": [...],
  "exclude_extensions": [".tmp", ".bak"]
}
```

2. Add processing logic in `should_process_file()`:
```python
if file_path.suffix in self.exclude_extensions:
    return False
```

### Custom Report Formats

Override `print_report()` or add new method:
```python
def export_json(self, output_path: Path):
    summary = self.get_summary()
    with open(output_path, 'w') as f:
        json.dump(summary, f, indent=2)
```

### Performance Optimizations

Potential improvements:
- Parallel file processing with `multiprocessing`
- Caching file metadata
- Incremental scanning (track changes)
- Streaming for large files

---

## Statistics Structure

### Summary Dictionary

```python
{
    'total_files': int,
    'total_lines': int,
    'code_lines': int,
    'comment_lines': int,
    'blank_lines': int,
    'by_language': {
        'LanguageName': {
            'files': int,
            'total_lines': int,
            'code_lines': int,
            'comment_lines': int,
            'blank_lines': int
        },
        ...
    }
}
```

### Report Format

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
...
======================================================================
```

---

## Error Handling

### File Reading Errors

- Encoding errors: Handled with `errors='ignore'`
- Permission errors: Warning printed, file skipped
- Missing files: Checked before processing

### Configuration Errors

- Missing file: Falls back to defaults
- Invalid JSON: Warning printed, defaults used
- Missing keys: Defaults merged

### Directory Errors

- Non-existent directory: Error message, exit code 1
- Not a directory: Error message, exit code 1
- Permission denied: Warning printed, directory skipped

---

## Testing Considerations

### Test Cases to Consider

1. **Pattern Matching:**
   - Exact matches
   - Wildcard matches
   - Path-based patterns
   - Case sensitivity

2. **Line Counting:**
   - Files with only comments
   - Files with only blank lines
   - Mixed content
   - Encoding issues

3. **Configuration:**
   - Valid JSON
   - Invalid JSON
   - Missing keys
   - Empty arrays

4. **Edge Cases:**
   - Empty directories
   - Symlinks
   - Very large files
   - Binary files (should be skipped by extension check)

---

## Future Enhancements

### Potential Features

1. **Output Formats:**
   - JSON export
   - CSV export
   - HTML report
   - XML output

2. **Advanced Filtering:**
   - Date-based filtering
   - Author-based filtering
   - Complexity metrics
   - Function/class counting

3. **Performance:**
   - Parallel processing
   - Incremental scanning
   - Caching

4. **Integration:**
   - Git hooks
   - CI/CD plugins
   - IDE extensions

---

## Maintenance Notes

### Code Organization

- Single-file application for simplicity
- Class-based design for extensibility
- Clear separation of concerns

### Configuration Management

- JSON format for human readability
- Defaults ensure functionality without config
- Command-line overrides for flexibility

### Documentation

- Inline comments for complex logic
- Docstrings for all public methods
- README for users
- ProjectContext for developers

---

## Version History

- **v1.0.0** (2025-11-28)
  - Initial release
  - Multi-language support
  - Configuration file with glob patterns
  - Command-line interface
  - Detailed statistics reporting

---

## Contact & Support

For issues, questions, or contributions, refer to the project repository.

---

**End of ProjectContext.md**

