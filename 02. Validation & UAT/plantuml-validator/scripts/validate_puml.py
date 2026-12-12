#!/usr/bin/env python3
# Adapted from osp-plantuml-validator for recursive Epic reporting. See THIRD_PARTY.md.
"""
PlantUML Validator - Comprehensive validation tool
Validates PlantUML files for syntax, logic, and rendering issues
"""

import os
import sys
import re
import json
import glob

if __package__:
    from .render_check import render_check
else:
    from render_check import render_check
from typing import Dict, List, Optional, Tuple
from datetime import datetime

# Fix Windows encoding issues
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

class PlantUMLValidationError:
    """Represents a validation error"""
    def __init__(self, line: int, message: str, severity: str = 'error'):
        self.line = line
        self.message = message
        self.severity = severity  # 'error' or 'warning'

    def __str__(self):
        return f"Line {self.line}: {self.message} [{self.severity}]"

class PlantUMLValidator:
    """Comprehensive PlantUML validator"""

    def __init__(self, plantuml_jar: Optional[str] = None):
        self.plantuml_jar = plantuml_jar
        self.errors = []
        self.warnings = []

    def validate_file(self, file_path: str) -> Dict:
        """Validate a single PlantUML file"""
        self.errors = []
        self.warnings = []

        result = {
            'file': file_path,
            'valid': True,
            'errors': [],
            'warnings': [],
            'diagram_type': None,
            'statistics': {},
            'timestamp': datetime.now().isoformat()
        }

        try:
            # Read file
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Basic structure validation
            self._validate_basic_structure(content)

            # Syntax validation
            self._validate_syntax(content)

            # Diagram type detection
            diagram_type = self._detect_diagram_type(content)
            result['diagram_type'] = diagram_type

            # Type-specific validation
            if diagram_type == 'crud':
                self._validate_crud_matrix(content)
            elif diagram_type == 'erd':
                self._validate_erd(content)
            elif diagram_type == 'activity':
                self._validate_activity(content)
            elif diagram_type == 'usecase':
                self._validate_usecase(content)

            # Generate statistics
            result['statistics'] = self._get_statistics(content)

            # Optional rendering validation
            if self.plantuml_jar:
                render_result = render_check(content, self.plantuml_jar, file_path)
                if not render_result['success']:
                    self.errors.extend(render_result['errors'])

            result['errors'] = [str(e) for e in self.errors]
            result['warnings'] = [str(w) for w in self.warnings]
            result['valid'] = len(self.errors) == 0

        except Exception as e:
            result['valid'] = False
            result['errors'] = [f"Failed to validate: {str(e)}"]

        return result

    def _validate_basic_structure(self, content: str):
        """Validate basic PlantUML structure"""
        if not content.strip():
            self.errors.append(PlantUMLValidationError(0, "File is empty"))
            return

        if '@startuml' not in content:
            self.errors.append(PlantUMLValidationError(0, "Missing @startuml tag"))

        if '@enduml' not in content:
            self.errors.append(PlantUMLValidationError(0, "Missing @enduml tag"))

        # Check tag order
        start_idx = content.find('@startuml')
        end_idx = content.find('@enduml')

        if start_idx > end_idx and end_idx != -1:
            self.errors.append(PlantUMLValidationError(0, "@enduml appears before @startuml"))

    def _validate_syntax(self, content: str):
        """Validate PlantUML syntax"""
        lines = content.split('\n')

        for i, line in enumerate(lines, 1):
            line = line.strip()

            # Skip comments and empty lines
            if not line or line.startswith("'") or line.startswith("!"):
                continue

            # Check for double asterisk errors
            if '* **' in line:
                self.errors.append(PlantUMLValidationError(i, f"Double asterisk error: {line}"))

            # Check entity definitions
            if 'entity "' in line and '{' in line:
                # Look for closing brace
                if not self._find_closing_brace(lines, i-1):
                    self.errors.append(PlantUMLValidationError(i, f"Unclosed entity definition: {line}"))

            # Check relationship syntax
            if '---' in line and '--' in line:
                self.warnings.append(PlantUMLValidationError(i, f"Using --- instead of -- for relationships"))

    def _validate_crud_matrix(self, content: str):
        """Validate CRUD matrix format"""
        # Check for table format
        if '|' not in content:
            self.errors.append(PlantUMLValidationError(0, "CRUD matrix should use table format with | separators"))
            return

        lines = content.split('\n')
        in_table = False
        header_found = False
        entity_count = 0

        for i, line in enumerate(lines, 1):
            if 'note as' in line and 'CRUD' in line.upper():
                in_table = True
                continue

            if not in_table:
                continue

            if 'Entity / Use Case' in line:
                header_found = True
                continue

            if header_found and '|' in line and 'end note' not in line:
                parts = [p.strip() for p in line.split('|') if p.strip()]

                if len(parts) < 2:
                    self.warnings.append(PlantUMLValidationError(i, "Row has insufficient columns"))
                    continue

                # First column is entity name
                if parts[0] and parts[0] not in ['Entity / Use Case', ':----------------']:
                    entity_count += 1

                # Validate CRUD values
                for j in range(1, len(parts)):
                    value = parts[j].upper()
                    if value and value not in ['C', 'R', 'U', 'D', '-', 'R U', 'C R', 'C R U']:
                        self.warnings.append(PlantUMLValidationError(i, f"Invalid CRUD value: {value}"))

            if 'end note' in line:
                break

        if entity_count == 0:
            self.warnings.append(PlantUMLValidationError(0, "No entities found in CRUD matrix"))

    def _validate_erd(self, content: str):
        """Validate ERD specifics"""
        # Count PKs and FKs
        pk_count = content.count('<<PK>>')
        fk_count = content.count('<<FK>>')

        if pk_count == 0:
            self.warnings.append(PlantUMLValidationError(0, "No Primary Keys found"))

        # Check entity relationships
        entity_pattern = r'entity\s+"([^"]+)"\s+as\s+(\w+)'
        entities = {}

        for match in re.finditer(entity_pattern, content):
            name, alias = match.groups()
            entities[alias] = name

        # Check FK references
        fk_pattern = r'\*(\w+):\s*\w+.*<<FK>>'
        for match in re.finditer(fk_pattern, content):
            fk_field = match.group(1)
            # Simple validation - could be enhanced with actual reference checking
            pass

    def _validate_activity(self, content: str):
        """Validate activity diagram"""
        if_count = content.count('if ')
        endif_count = content.count('endif')

        if if_count != endif_count:
            self.errors.append(PlantUMLValidationError(0, f"Mismatched if/endif: {if_count} if, {endif_count} endif"))

    def _validate_usecase(self, content: str):
        """Validate use case diagram"""
        actor_count = len(re.findall(r'actor\s+"', content))
        usecase_count = len(re.findall(r'usecase\s+"', content))

        if actor_count == 0 and 'actor' in content.lower():
            self.warnings.append(PlantUMLValidationError(0, "No actors defined"))

        if usecase_count == 0 and 'usecase' in content.lower():
            self.warnings.append(PlantUMLValidationError(0, "No use cases defined"))

    def _detect_diagram_type(self, content: str) -> str:
        """Detect diagram type"""
        content_lower = content.lower()

        if '| entity / use case |' in content_lower or 'crud' in content_lower:
            return 'crud'
        elif 'entity "' in content and ('<<pk>>' in content_lower or '<<fk>>' in content_lower):
            return 'erd'
        elif 'if ' in content_lower or 'while' in content_lower or 'repeat' in content_lower:
            return 'activity'
        elif 'actor ' in content or 'usecase ' in content.lower():
            return 'usecase'
        else:
            return 'other'

    def _get_statistics(self, content: str) -> Dict:
        """Generate diagram statistics"""
        return {
            'lines': len(content.split('\n')),
            'entities': len(re.findall(r'entity\s+"', content)),
            'objects': len(re.findall(r'object\s+"', content)),
            'actors': len(re.findall(r'actor\s+"', content)),
            'usecases': len(re.findall(r'usecase\s+"', content)),
            'relationships': len(re.findall(r'(--|->|<-)', content)),
            'notes': len(re.findall(r'note\s+', content)),
            'themes': len(re.findall(r'!theme', content))
        }

    def _find_closing_brace(self, lines: List[str], start_idx: int) -> bool:
        """Find closing brace for entity definition"""
        depth = 0
        for i in range(start_idx, len(lines)):
            line = lines[i]
            depth += line.count('{')
            depth -= line.count('}')
            if depth == 0:
                return True
        return False

    def validate_epic(self, epic_path: str = None) -> Dict:
        """Validate all PlantUML files in an epic"""
        epic_path = epic_path or os.getcwd()
        pattern = os.path.join(epic_path, '**', '*.puml') if os.path.isdir(epic_path) else epic_path
        files = sorted(f for f in glob.glob(pattern, recursive=True) if os.path.isfile(f))
        results = []
        all_valid = bool(files)

        for file_path in files:
            result = self.validate_file(file_path)
            results.append(result)
            if not result['valid']:
                all_valid = False

        return {
            'epic_path': epic_path,
            'files_validated': len(files),
            'all_valid': all_valid,
            'results': results,
            'timestamp': datetime.now().isoformat()
        }


def main():
    """Command line interface"""
    import argparse

    parser = argparse.ArgumentParser(description='PlantUML Validator')
    parser.add_argument('path', nargs='?', help='File or glob pattern to validate')
    parser.add_argument('--epic', action='store_true', help='Validate current epic directory')
    parser.add_argument('--report', action='store_true', help='Generate JSON report')
    parser.add_argument('--output', help='Output file for report')
    parser.add_argument('--plantuml-jar', help='Path to PlantUML JAR file')

    args = parser.parse_args()

    # Initialize validator
    validator = PlantUMLValidator(args.plantuml_jar)

    # Determine what to validate
    if args.epic:
        result = validator.validate_epic(args.path)

        print(f"\nValidated {result['files_validated']} files")
        print(f"Result: {'All valid' if result['all_valid'] else 'Some files have errors'}")

        for file_result in result['results']:
            status = '✓' if file_result['valid'] else '✗'
            print(f"  {status} {file_result['file']}")

            for error in file_result['errors']:
                print(f"    ERROR: {error}")

            for warning in file_result['warnings']:
                print(f"    WARNING: {warning}")

    elif args.path:
        if os.path.isfile(args.path):
            result = validator.validate_file(args.path)
            print(f"\nValidating: {args.path}")
            print(f"Type: {result['diagram_type']}")
            print(f"Valid: {result['valid']}")

            if result['errors']:
                print("\nErrors:")
                for error in result['errors']:
                    print(f"  - {error}")

            if result['warnings']:
                print("\nWarnings:")
                for warning in result['warnings']:
                    print(f"  - {warning}")

        else:
            # Glob pattern
            files = glob.glob(args.path)
            for file_path in files:
                result = validator.validate_file(file_path)
                status = '✓' if result['valid'] else '✗'
                print(f"{status} {os.path.basename(file_path)}")

    else:
        # Default to current directory .puml files
        files = glob.glob('*.puml')
        if not files:
            print("No .puml files found in current directory")
            return

        for file_path in files:
            result = validator.validate_file(file_path)
            status = '✓' if result['valid'] else '✗'
            print(f"{status} {os.path.basename(file_path)}")

    # Save report if requested
    if args.report:
        report_data = {
            'validation_results': result if 'result' in locals() else [],
            'timestamp': datetime.now().isoformat()
        }

        output_file = args.output or f'validation_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2)

        print(f"\nReport saved to: {output_file}")
    if args.epic:
        return 0 if result['all_valid'] else 1


if __name__ == '__main__':
    sys.exit(main())
