#!/usr/bin/env python3
"""
PlantUML Fixer - Automatically fixes common PlantUML errors
"""

import os
import re
import sys
from typing import List, Tuple

# Fix Windows encoding issues
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

class PlantUMLFixer:
    """Fixes common PlantUML errors"""

    def __init__(self):
        self.fixes_applied = []

    def fix_file(self, file_path: str) -> Tuple[bool, List[str]]:
        """Fix a PlantUML file"""
        self.fixes_applied = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            return False, [f"Cannot read file: {str(e)}"]

        original = content
        content = self._apply_fixes(content)

        # Write back if changed
        if content != original:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True, self.fixes_applied

        return False, self.fixes_applied

    def _apply_fixes(self, content: str) -> str:
        """Apply all fixes to content"""
        lines = content.split('\n')
        new_lines = []

        for line in lines:
            fixed_line = self._fix_line(line)
            new_lines.append(fixed_line)

        content = '\n'.join(new_lines)

        # Apply multi-line fixes
        content = self._fix_structure(content)
        content = self._fix_crud_format(content)

        return content

    def _fix_line(self, line: str) -> str:
        """Fix individual line issues"""
        # Fix double asterisk errors
        if '* **' in line and '<<PK>>' in line:
            line = line.replace('* **', '*')
            self.fixes_applied.append("Fixed double asterisk in PK definition")
        elif '* **' in line and '<<FK>>' in line:
            line = line.replace('* **', '*')
            self.fixes_applied.append("Fixed double asterisk in FK definition")
        elif '* **' in line and '<<UK>>' in line:
            line = line.replace('* **', '*')
            self.fixes_applied.append("Fixed double asterisk in UK definition")

        # Fix tbl_ prefixes
        if 'entity "tbl_' in line:
            line = line.replace('entity "tbl_', 'entity "')
            self.fixes_applied.append("Removed tbl_ prefix from entity name")
        elif 'object "tbl_' in line:
            line = line.replace('object "tbl_', 'object "')
            self.fixes_applied.append("Removed tbl_ prefix from object name")

        # Fix relationship syntax
        if '---' in line and '--' in line and '----' not in line:
            # Only fix simple cases
            if line.count('---') == line.count('--'):
                line = line.replace('---', '--')
                self.fixes_applied.append("Fixed relationship syntax (--- to --)")

        return line

    def _fix_structure(self, content: str) -> str:
        """Fix structural issues"""
        # Ensure @startuml and @enduml
        if not content.strip().startswith('@startuml'):
            content = '@startuml\n' + content
            self.fixes_applied.append("Added missing @startuml")

        if '@enduml' not in content:
            content = content + '\n@enduml'
            self.fixes_applied.append("Added missing @enduml")

        # Add theme if missing
        if '!theme' not in content:
            # Insert after @startuml
            content = content.replace('@startuml', '@startuml\n!theme plain')
            self.fixes_applied.append("Added default theme")

        return content

    def _fix_crud_format(self, content: str) -> str:
        """Fix CRUD matrix format"""
        # Convert actor-object CRUD to table format (if detected)
        if 'actor "' in content and 'object "' in content and 'CRUD' not in content.upper():
            # Check if it looks like a CRUD matrix
            actor_lines = [l for l in content.split('\n') if 'actor "' in l]
            object_lines = [l for l in content.split('\n') if 'object "' in l]
            relationship_lines = [l for l in content.split('\n') if '-up->' in l]

            if len(actor_lines) > 1 and len(object_lines) > 1 and len(relationship_lines) > 5:
                self.fixes_applied.append("Detected CRUD matrix in old format - recommend manual conversion to table format")
                # Note: Full automatic conversion is complex and error-prone
                # This is better left to manual editing

        return content


def main():
    """Command line interface"""
    import argparse
    import glob

    parser = argparse.ArgumentParser(description='PlantUML Fixer')
    parser.add_argument('path', nargs='?', help='File or glob pattern to fix')
    parser.add_argument('--epic', action='store_true', help='Fix current epic directory')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be fixed without making changes')

    args = parser.parse_args()
    fixer = PlantUMLFixer()

    # Determine files to process
    files = []
    if args.epic:
        files = glob.glob('*.puml')
    elif args.path:
        if os.path.isfile(args.path):
            files = [args.path]
        else:
            files = glob.glob(args.path)
    else:
        # Default to current directory .puml files
        files = glob.glob('*.puml')

    if not files:
        print("No .puml files found")
        return

    print(f"Found {len(files)} .puml files")

    total_fixed = 0
    for file_path in files:
        print(f"\nProcessing {os.path.basename(file_path)}...")

        if args.dry_run:
            # Read and check what would be fixed
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            original = content
            fixed = fixer._apply_fixes(content)

            if fixed != original:
                print("  Would fix:")
                for fix in fixer.fixes_applied:
                    print(f"    - {fix}")
        else:
            # Actually fix the file
            changed, fixes = fixer.fix_file(file_path)

            if changed:
                print(f"  Fixed ({len(fixes)} fixes):")
                for fix in fixes:
                    print(f"    - {fix}")
                total_fixed += 1
            else:
                print("  No fixes needed")

    print(f"\nSummary: {total_fixed} file(s) fixed")


if __name__ == '__main__':
    main()