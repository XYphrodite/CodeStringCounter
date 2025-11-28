#!/usr/bin/env python3
"""
Code String Counter - A tool to count lines of code in a project.
"""

import os
import argparse
import json
import fnmatch
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
import re


class CodeCounter:
    """Counts lines of code in files."""
    
    # File extensions to process
    SUPPORTED_EXTENSIONS = {
        '.py': 'Python',
        '.js': 'JavaScript',
        '.jsx': 'JavaScript',
        '.ts': 'TypeScript',
        '.tsx': 'TypeScript',
        '.java': 'Java',
        '.cs': 'C#',
        '.cpp': 'C++',
        '.c': 'C',
        '.h': 'C/C++ Header',
        '.hpp': 'C++ Header',
        '.tpp': 'C++',
        '.go': 'Go',
        '.rs': 'Rust',
        '.rb': 'Ruby',
        '.php': 'PHP',
        '.swift': 'Swift',
        '.kt': 'Kotlin',
        '.scala': 'Scala',
        '.clj': 'Clojure',
        '.sh': 'Shell',
        '.bash': 'Bash',
        '.ps1': 'PowerShell',
        '.sql': 'SQL',
        '.html': 'HTML',
        '.css': 'CSS',
        '.scss': 'SCSS',
        '.sass': 'SASS',
        '.vue': 'Vue',
        '.xml': 'XML',
        '.json': 'JSON',
        '.yaml': 'YAML',
        '.yml': 'YAML',
        '.toml': 'TOML',
        '.md': 'Markdown',
    }
    
    # Comment patterns for different languages
    COMMENT_PATTERNS = {
        'single_line': {
            'Python': r'^\s*#',
            'JavaScript': r'^\s*//',
            'TypeScript': r'^\s*//',
            'Java': r'^\s*//',
            'C#': r'^\s*//',
            'C++': r'^\s*//',
            'C': r'^\s*//',
            'C/C++ Header': r'^\s*//',
            'C++ Header': r'^\s*//',
            'Go': r'^\s*//',
            'Rust': r'^\s*//',
            'Ruby': r'^\s*#',
            'PHP': r'^\s*//',
            'Swift': r'^\s*//',
            'Kotlin': r'^\s*//',
            'Scala': r'^\s*//',
            'Clojure': r'^\s*;',
            'Shell': r'^\s*#',
            'Bash': r'^\s*#',
            'PowerShell': r'^\s*#',
            'SQL': r'^\s*--',
            'SCSS': r'^\s*//',
            'SASS': r'^\s*//',
        },
        'multi_line': {
            'Python': (r'^\s*""".*?"""', r"^\s*'''.*?'''"),
            'JavaScript': (r'/\*.*?\*/', r'//.*'),
            'TypeScript': (r'/\*.*?\*/', r'//.*'),
            'Java': (r'/\*.*?\*/', r'//.*'),
            'C#': (r'/\*.*?\*/', r'//.*'),
            'C++': (r'/\*.*?\*/', r'//.*'),
            'C': (r'/\*.*?\*/', r'//.*'),
            'C/C++ Header': (r'/\*.*?\*/', r'//.*'),
            'C++ Header': (r'/\*.*?\*/', r'//.*'),
            'Go': (r'/\*.*?\*/', r'//.*'),
            'Rust': (r'/\*.*?\*/', r'//.*'),
            'PHP': (r'/\*.*?\*/', r'//.*'),
            'Swift': (r'/\*.*?\*/', r'//.*'),
            'Kotlin': (r'/\*.*?\*/', r'//.*'),
            'Scala': (r'/\*.*?\*/', r'//.*'),
        }
    }
    
    def __init__(self, exclude_comments: bool = False, exclude_blank: bool = False,
                 exclude_folders: List[str] = None, exclude_files: List[str] = None):
        """
        Initialize the code counter.
        
        Args:
            exclude_comments: If True, exclude comment lines from count
            exclude_blank: If True, exclude blank lines from count
            exclude_folders: List of folder patterns to exclude (supports glob)
            exclude_files: List of file patterns to exclude (supports glob)
        """
        self.exclude_comments = exclude_comments
        self.exclude_blank = exclude_blank
        self.exclude_folders = exclude_folders or []
        self.exclude_files = exclude_files or []
        self.stats: Dict[str, Dict[str, int]] = defaultdict(lambda: {
            'files': 0,
            'total_lines': 0,
            'code_lines': 0,
            'comment_lines': 0,
            'blank_lines': 0
        })
    
    def get_language(self, file_path: Path) -> str:
        """Get the language name for a file based on its extension."""
        ext = file_path.suffix.lower()
        return self.SUPPORTED_EXTENSIONS.get(ext, 'Unknown')
    
    def is_comment_line(self, line: str, language: str) -> bool:
        """Check if a line is a comment."""
        if language not in self.COMMENT_PATTERNS['single_line']:
            return False
        
        pattern = self.COMMENT_PATTERNS['single_line'][language]
        return bool(re.match(pattern, line))
    
    def count_lines_in_file(self, file_path: Path) -> Tuple[int, int, int]:
        """
        Count lines in a file.
        
        Returns:
            Tuple of (total_lines, code_lines, comment_lines, blank_lines)
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"Warning: Could not read {file_path}: {e}")
            return 0, 0, 0, 0
        
        language = self.get_language(file_path)
        total_lines = len(lines)
        code_lines = 0
        comment_lines = 0
        blank_lines = 0
        
        for line in lines:
            stripped = line.strip()
            
            # Check for blank line
            if not stripped:
                blank_lines += 1
                continue
            
            # Check for comment
            if self.is_comment_line(line, language):
                comment_lines += 1
                continue
            
            # It's a code line
            code_lines += 1
        
        return total_lines, code_lines, comment_lines, blank_lines
    
    def should_process_file(self, file_path: Path) -> bool:
        """
        Check if a file should be processed.
        
        Args:
            file_path: Path to the file to check
            
        Returns:
            True if file should be processed, False otherwise
        """
        # Check extension
        if file_path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            return False
        
        # Check file name patterns (glob matching)
        file_name = file_path.name
        for pattern in self.exclude_files:
            if fnmatch.fnmatch(file_name, pattern):
                return False
        
        # Check full path patterns (for patterns with paths)
        file_str = str(file_path)
        for pattern in self.exclude_files:
            # If pattern contains path separators, match against full path
            if os.sep in pattern or '/' in pattern:
                if fnmatch.fnmatch(file_str, pattern) or fnmatch.fnmatch(file_str, f"*{pattern}"):
                    return False
        
        return True
    
    def should_process_folder(self, folder_name: str, folder_path: Path) -> bool:
        """
        Check if a folder should be processed.
        
        Args:
            folder_name: Name of the folder
            folder_path: Full path to the folder
            
        Returns:
            True if folder should be processed, False otherwise
        """
        # Check folder name patterns (glob matching)
        for pattern in self.exclude_folders:
            if fnmatch.fnmatch(folder_name, pattern):
                return False
        
        # Check full path patterns
        folder_str = str(folder_path)
        for pattern in self.exclude_folders:
            # If pattern contains path separators, match against full path
            if os.sep in pattern or '/' in pattern:
                if fnmatch.fnmatch(folder_str, pattern) or fnmatch.fnmatch(folder_str, f"*{pattern}"):
                    return False
        
        return True
    
    def count_directory(self, directory: Path) -> None:
        """
        Recursively count lines in all supported files in a directory.
        
        Args:
            directory: Directory to scan
        """
        for root, dirs, files in os.walk(directory):
            # Filter out excluded directories
            dirs[:] = [
                d for d in dirs 
                if self.should_process_folder(d, Path(root) / d)
            ]
            
            for file in files:
                file_path = Path(root) / file
                
                if not self.should_process_file(file_path):
                    continue
                
                language = self.get_language(file_path)
                total, code, comments, blank = self.count_lines_in_file(file_path)
                
                if total > 0:
                    self.stats[language]['files'] += 1
                    self.stats[language]['total_lines'] += total
                    self.stats[language]['code_lines'] += code
                    self.stats[language]['comment_lines'] += comments
                    self.stats[language]['blank_lines'] += blank
    
    def get_summary(self) -> Dict[str, any]:
        """Get summary statistics."""
        total_files = sum(stats['files'] for stats in self.stats.values())
        total_code_lines = sum(stats['code_lines'] for stats in self.stats.values())
        total_comment_lines = sum(stats['comment_lines'] for stats in self.stats.values())
        total_blank_lines = sum(stats['blank_lines'] for stats in self.stats.values())
        total_lines = sum(stats['total_lines'] for stats in self.stats.values())
        
        return {
            'total_files': total_files,
            'total_lines': total_lines,
            'code_lines': total_code_lines,
            'comment_lines': total_comment_lines,
            'blank_lines': total_blank_lines,
            'by_language': dict(self.stats)
        }
    
    def print_report(self) -> None:
        """Print a formatted report of the code statistics."""
        summary = self.get_summary()
        
        print("\n" + "=" * 70)
        print("CODE STATISTICS REPORT")
        print("=" * 70)
        
        # Overall summary
        print(f"\nTotal Files: {summary['total_files']}")
        print(f"Total Lines: {summary['total_lines']}")
        print(f"Code Lines: {summary['code_lines']}")
        print(f"Comment Lines: {summary['comment_lines']}")
        print(f"Blank Lines: {summary['blank_lines']}")
        
        # By language
        if summary['by_language']:
            print("\n" + "-" * 70)
            print("BY LANGUAGE:")
            print("-" * 70)
            print(f"{'Language':<20} {'Files':<10} {'Code Lines':<15} {'Total Lines':<15}")
            print("-" * 70)
            
            # Sort by code lines descending
            sorted_languages = sorted(
                summary['by_language'].items(),
                key=lambda x: x[1]['code_lines'],
                reverse=True
            )
            
            for language, stats in sorted_languages:
                if stats['files'] > 0:
                    print(f"{language:<20} {stats['files']:<10} {stats['code_lines']:<15} {stats['total_lines']:<15}")
        
        print("\n" + "=" * 70)


def load_config(config_path: Optional[Path] = None) -> Dict[str, List[str]]:
    """
    Load exclusion configuration from JSON file.
    
    Args:
        config_path: Path to config file (default: code_counter.json in current directory)
        
    Returns:
        Dictionary with 'exclude_folders' and 'exclude_files' lists
    """
    if config_path is None:
        config_path = Path('code_counter.json')
    
    default_config = {
        'exclude_folders': [
            'node_modules', '.git', '__pycache__', '.venv', 'venv',
            '.env', 'dist', 'build', '.idea', '.vscode', 'target', 'bin', 'obj'
        ],
        'exclude_files': []
    }
    
    if not config_path.exists():
        return default_config
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Ensure both keys exist
        result = {
            'exclude_folders': config.get('exclude_folders', default_config['exclude_folders']),
            'exclude_files': config.get('exclude_files', default_config['exclude_files'])
        }
        
        # Merge with defaults if needed
        if not result['exclude_folders']:
            result['exclude_folders'] = default_config['exclude_folders']
        
        return result
    except (json.JSONDecodeError, IOError) as e:
        print(f"Warning: Could not load config file '{config_path}': {e}")
        print("Using default exclusions.")
        return default_config


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Count lines of code in a project',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python code_counter.py                    # Count current directory
  python code_counter.py /path/to/project   # Count specific directory
  python code_counter.py --exclude-comments # Exclude comment lines
  python code_counter.py --exclude-blank    # Exclude blank lines
        """
    )
    
    parser.add_argument(
        'directory',
        nargs='?',
        default='.',
        help='Directory to scan (default: current directory)'
    )
    
    parser.add_argument(
        '--exclude-comments',
        action='store_true',
        help='Exclude comment lines from code count'
    )
    
    parser.add_argument(
        '--exclude-blank',
        action='store_true',
        help='Exclude blank lines from code count'
    )
    
    parser.add_argument(
        '--exclude',
        action='append',
        default=[],
        help='Additional file patterns to exclude (can be used multiple times, supports glob)'
    )
    
    parser.add_argument(
        '--exclude-folder',
        action='append',
        default=[],
        help='Additional folder patterns to exclude (can be used multiple times, supports glob)'
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default=None,
        help='Path to configuration file (default: code_counter.json)'
    )
    
    args = parser.parse_args()
    
    directory = Path(args.directory).resolve()
    
    if not directory.exists():
        print(f"Error: Directory '{directory}' does not exist.")
        return 1
    
    if not directory.is_dir():
        print(f"Error: '{directory}' is not a directory.")
        return 1
    
    # Load configuration
    config_path = Path(args.config) if args.config else None
    config = load_config(config_path)
    
    # Merge command-line exclusions with config
    exclude_folders = config['exclude_folders'] + args.exclude_folder
    exclude_files = config['exclude_files'] + args.exclude
    
    print(f"Scanning directory: {directory}")
    if config_path or Path('code_counter.json').exists():
        print(f"Using configuration: {config_path or 'code_counter.json'}")
    print("This may take a moment...")
    
    counter = CodeCounter(
        exclude_comments=args.exclude_comments,
        exclude_blank=args.exclude_blank,
        exclude_folders=exclude_folders,
        exclude_files=exclude_files
    )
    
    counter.count_directory(directory)
    counter.print_report()
    
    return 0


if __name__ == '__main__':
    exit(main())

