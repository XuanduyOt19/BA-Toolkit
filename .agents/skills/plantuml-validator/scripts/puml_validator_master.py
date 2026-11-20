#!/usr/bin/env python3
# Adapted from osp-plantuml-validator. BA-Skills revision: recursive Epic checks,
# per-file diagnostics and consistent report/exit status. See THIRD_PARTY.md.
"""
PlantUML Master Validator - Kết hợp các tính năng tốt nhất từ nhiều validator
Hỗ trợ validation, auto-fix, và generating reports
"""

import os
import re
import sys
import json
import glob

if __package__:
    from .render_check import render_check
else:
    from render_check import render_check
import argparse
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime

# Fix Windows encoding issues
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

class PlantUMLValidationError:
    """Represents a validation error or warning"""
    def __init__(self, line: int, message: str, severity: str = 'error', fixable: bool = False):
        self.line = line
        self.message = message
        self.severity = severity  # 'error' or 'warning'
        self.fixable = fixable

    def __str__(self):
        prefix = "✓" if self.fixable else "✗"
        return f"{prefix} Line {self.line}: {self.message} [{self.severity}]"

class PlantUMLMasterValidator:
    """Comprehensive PlantUML validator with advanced features"""

    def __init__(self, plantuml_jar: Optional[str] = None, auto_fix: bool = False):
        self.plantuml_jar = plantuml_jar
        self.auto_fix = auto_fix
        self.fixes_applied = []

    def validate_file(self, file_path: str) -> Dict:
        """Validate a single PlantUML file with comprehensive checks"""
        errors = []
        warnings = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    content = f.read()
                warnings.append(PlantUMLValidationError(0, "File encoded with latin-1, should be UTF-8", 'warning', False))
            except Exception as e:
                return {
                    'file': file_path,
                    'valid': False,
                    'errors': [f"Cannot read file: {str(e)}"],
                    'warnings': [],
                    'fixes_applied': []
                }

        lines = content.split('\n')

        # 1. Basic structure checks
        errors.extend(self._check_basic_structure(content))

        # 2. Syntax validation
        syntax_errors, syntax_warnings = self._check_syntax(lines)
        errors.extend(syntax_errors)
        warnings.extend(syntax_warnings)

        # 3. Special character checks
        char_errors, char_warnings = self._check_special_chars(content)
        errors.extend(char_errors)
        warnings.extend(char_warnings)

        # 4. Relationship validation
        rel_errors, rel_warnings = self._check_relationships(content)
        errors.extend(rel_errors)
        warnings.extend(rel_warnings)

        # 5. Diagram-type specific validation
        diagram_type = self._detect_diagram_type(content)
        type_errors, type_warnings = self._validate_by_type(content, diagram_type)
        errors.extend(type_errors)
        warnings.extend(type_warnings)

        # Auto-fix if enabled
        if self.auto_fix and errors:
            original_content = content
            content, fixes = self._auto_fix(content, errors + warnings)
            if fixes and content != original_content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                result = self.validate_file(file_path)
                result['fixes_applied'] = fixes + result['fixes_applied']
                return result

        if self.plantuml_jar:
            errors.extend(render_check(content, self.plantuml_jar, file_path)['errors'])

        return {
            'file': file_path,
            'valid': len(errors) == 0,
            'errors': [str(e) for e in errors],
            'warnings': [str(w) for w in warnings],
            'diagram_type': diagram_type,
            'fixes_applied': [],
            'statistics': self._get_statistics(content)
        }

    def _check_basic_structure(self, content: str) -> List[PlantUMLValidationError]:
        """Check basic PlantUML structure"""
        errors = []

        if not content.strip():
            errors.append(PlantUMLValidationError(0, "File is empty", 'error', False))
            return errors

        if not re.search(r'@startuml', content, re.IGNORECASE):
            errors.append(PlantUMLValidationError(0, "Missing @startuml directive", 'error', True))

        if not re.search(r'@enduml', content, re.IGNORECASE):
            errors.append(PlantUMLValidationError(0, "Missing @enduml directive", 'error', True))

        # Check tag order
        start_idx = content.find('@startuml')
        end_idx = content.find('@enduml')

        if start_idx > end_idx and end_idx != -1:
            errors.append(PlantUMLValidationError(0, "@enduml appears before @startuml", 'error', True))

        return errors

    def _check_syntax(self, lines: List[str]) -> Tuple[List[PlantUMLValidationError], List[PlantUMLValidationError]]:
        """Check PlantUML syntax"""
        errors = []
        warnings = []

        for i, line in enumerate(lines, 1):
            line = line.strip()

            # Skip comments and empty lines
            if not line or line.startswith("'") or line.startswith("!") or line.startswith("/"):
                continue

            # Check for double asterisk errors
            if '* **' in line:
                errors.append(PlantUMLValidationError(i, f"Double asterisk error: {line}", 'error', True))

            # Check entity definitions
            if 'entity "' in line and '{' in line:
                # Look for closing brace
                if not self._find_closing_brace(lines, i-1):
                    errors.append(PlantUMLValidationError(i, f"Unclosed entity definition: {line}", 'error', True))

            # Check PK/FK notation
            if '<<PK>>' in line or '<<FK>>' in line or '<<UK>>' in line:
                if '* **' in line:
                    errors.append(PlantUMLValidationError(i, f"Invalid key notation with double asterisk: {line}", 'error', True))

            # Check relationship syntax
            if '---' in line and '--' in line and '----' not in line:
                if line.count('---') == line.count('--'):
                    warnings.append(PlantUMLValidationError(i, f"Using --- instead of -- for relationships: {line}", 'warning', True))

        return errors, warnings

    def _check_special_chars(self, content: str) -> Tuple[List[PlantUMLValidationError], List[PlantUMLValidationError]]:
        """Check for special character issues"""
        errors = []
        warnings = []

        # Check UTF-8 BOM
        if content.startswith('\ufeff'):
            errors.append(PlantUMLValidationError(0, "File contains UTF-8 BOM", 'error', True))

        return errors, warnings

    def _check_relationships(self, content: str) -> Tuple[List[PlantUMLValidationError], List[PlantUMLValidationError]]:
        """Check entity relationships"""
        errors = []
        warnings = []

        # Find all entities
        entities = re.findall(r'entity\s+"([^"]+)"\s+as\s+(\w+)', content)
        entity_names = [e[0] for e in entities]
        entity_aliases = [e[1] for e in entities]

        # Find all relationships
        relationships = re.findall(r'(\w+)\s*[-.]{1,2}\s*[ox"<>]*\s*[-.]{1,2}\s*(\w+)', content)

        for rel in relationships:
            from_entity = rel[0]
            to_entity = rel[1]

            # Check if entities exist
            if from_entity not in entity_aliases and from_entity not in entity_names:
                if from_entity not in ['note', 'legend', 'title', 'skinparam', 'actor']:
                    warnings.append(PlantUMLValidationError(0, f"Possible undefined reference: {from_entity}", 'warning', False))

            if to_entity not in entity_aliases and to_entity not in entity_names:
                if to_entity not in ['note', 'legend', 'title', 'skinparam', 'actor']:
                    warnings.append(PlantUMLValidationError(0, f"Possible undefined reference: {to_entity}", 'warning', False))

        return errors, warnings

    def _detect_diagram_type(self, content: str) -> str:
        """Detect diagram type"""
        content_lower = content.lower()

        if re.search(r'(?im)^\s*(?:if\s*\(|start\s*$)', content):
            return 'activity'
        if '| entity / use case |' in content_lower or 'note as crud' in content_lower or re.search(r'(?im)^@startuml\s+[^\n]*crud', content):
            return 'crud'
        elif 'entity "' in content and ('<<pk>>' in content_lower or '<<fk>>' in content_lower):
            return 'erd'
        elif 'if ' in content_lower or 'while' in content_lower or 'repeat' in content_lower:
            return 'activity'
        elif 'actor ' in content or 'usecase ' in content.lower():
            return 'usecase'
        elif 'class ' in content and '{' in content:
            return 'class'
        else:
            return 'other'

    def _validate_by_type(self, content: str, diagram_type: str) -> Tuple[List[PlantUMLValidationError], List[PlantUMLValidationError]]:
        """Type-specific validation"""
        errors = []
        warnings = []

        if diagram_type == 'crud':
            errors, warnings = self._validate_crud(content)
        elif diagram_type == 'erd':
            errors, warnings = self._validate_erd(content)
        elif diagram_type == 'activity':
            errors, warnings = self._validate_activity(content)
        elif diagram_type == 'usecase':
            errors, warnings = self._validate_usecase(content)

        return errors, warnings

    def _validate_crud(self, content: str) -> Tuple[List[PlantUMLValidationError], List[PlantUMLValidationError]]:
        """Validate CRUD matrix format"""
        errors = []
        warnings = []

        # Check for table format
        if '|' not in content:
            errors.append(PlantUMLValidationError(0, "CRUD matrix should use table format with | separators", 'error', False))
            return errors, warnings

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
                    warnings.append(PlantUMLValidationError(i, "Row has insufficient columns", 'warning', False))
                    continue

                # First column is entity name
                if parts[0] and parts[0] not in ['Entity / Use Case', ':----------------']:
                    entity_count += 1

                # Validate CRUD values
                for j in range(1, len(parts)):
                    value = parts[j].upper()
                    if value and value not in ['C', 'R', 'U', 'D', '-', 'R U', 'C R', 'C R U']:
                        warnings.append(PlantUMLValidationError(i, f"Invalid CRUD value: {value}", 'warning', False))

            if 'end note' in line:
                break

        if entity_count == 0:
            warnings.append(PlantUMLValidationError(0, "No entities found in CRUD matrix", 'warning', False))

        return errors, warnings

    def _validate_erd(self, content: str) -> Tuple[List[PlantUMLValidationError], List[PlantUMLValidationError]]:
        """Validate ERD specifics"""
        errors = []
        warnings = []

        # Count PKs and FKs
        pk_count = content.count('<<PK>>')
        fk_count = content.count('<<FK>>')

        if pk_count == 0:
            warnings.append(PlantUMLValidationError(0, "No Primary Keys found", 'warning', False))

        return errors, warnings

    def _validate_activity(self, content: str) -> Tuple[List[PlantUMLValidationError], List[PlantUMLValidationError]]:
        """Validate activity diagram"""
        errors = []
        warnings = []

        if_count = len(re.findall(r'(?im)^\s*if\s*\(', content))
        endif_count = len(re.findall(r'(?im)^\s*endif\b', content))

        if if_count != endif_count:
            errors.append(PlantUMLValidationError(0, f"Mismatched if/endif: {if_count} if, {endif_count} endif", 'error', True))

        return errors, warnings

    def _validate_usecase(self, content: str) -> Tuple[List[PlantUMLValidationError], List[PlantUMLValidationError]]:
        """Validate use case diagram"""
        errors = []
        warnings = []

        actor_count = len(re.findall(r'actor\s+"', content))
        usecase_count = len(re.findall(r'usecase\s+"', content))

        if actor_count == 0 and 'actor' in content.lower():
            warnings.append(PlantUMLValidationError(0, "No actors defined", 'warning', False))

        return errors, warnings

    def _get_statistics(self, content: str) -> Dict:
        """Generate diagram statistics"""
        return {
            'lines': len(content.split('\n')),
            'entities': len(re.findall(r'entity\s+"', content)),
            'objects': len(re.findall(r'object\s+"', content)),
            'actors': len(re.findall(r'actor\s+"', content)),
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

    def _auto_fix(self, content: str, issues: List[PlantUMLValidationError]) -> Tuple[str, List[str]]:
        """Auto-fix common issues"""
        fixes = []
        original = content

        # Fix double asterisk errors
        if '* **' in content:
            content = re.sub(r'\*\s*\*\*([^:]+):', r'*\1:', content)
            fixes.append("Fixed double asterisk errors")

        # Add missing tags
        if '@startuml' not in content:
            content = '@startuml\n' + content
            fixes.append("Added missing @startuml")

        if '@enduml' not in content:
            content = content + '\n@enduml'
            fixes.append("Added missing @enduml")

        # Remove UTF-8 BOM
        if content.startswith('\ufeff'):
            content = content[1:]
            fixes.append("Removed UTF-8 BOM")

        return content, fixes

    def validate_directory(self, directory: str, pattern: str = "*.puml", recursive: bool = False) -> Dict:
        """Validate all PlantUML files in directory"""
        if recursive:
            pattern = os.path.join(directory, "**", pattern)
            files = glob.glob(pattern, recursive=True)
        else:
            pattern = os.path.join(directory, pattern)
            files = glob.glob(pattern)

        results = []
        files = sorted(path for path in files if os.path.isfile(path))
        all_valid = bool(files)

        for file_path in files:
            result = self.validate_file(file_path)
            results.append(result)
            if not result['valid']:
                all_valid = False

        return {
            'directory': directory,
            'files_validated': len(files),
            'all_valid': all_valid,
            'results': results,
            'timestamp': datetime.now().isoformat()
        }

    def generate_report(self, results: Dict, output_file: Optional[str] = None) -> str:
        """Generate validation report"""
        report = {
            'validation_report': {
                'timestamp': datetime.now().isoformat(),
                'summary': {
                    'files_validated': results.get('files_validated', 0),
                    'files_valid': sum(1 for r in results.get('results', []) if r['valid']),
                    'files_invalid': sum(1 for r in results.get('results', []) if not r['valid']),
                    'total_errors': sum(len(r.get('errors', [])) for r in results.get('results', [])),
                    'total_warnings': sum(len(r.get('warnings', [])) for r in results.get('results', [])),
                },
                'files': results.get('results', []),
                'plantuml_jar_available': self.plantuml_jar is not None and os.path.exists(self.plantuml_jar)
            }
        }

        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            return output_file

        return json.dumps(report, indent=2, ensure_ascii=False)


def main():
    """Command line interface"""
    parser = argparse.ArgumentParser(
        description='PlantUML Master Validator - Comprehensive validation tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Validate single file
  python puml_validator_master.py diagram.puml

  # Validate directory
  python puml_validator_master.py --directory ./diagrams

  # Auto-fix errors
  python puml_validator_master.py --directory ./diagrams --fix

  # Generate report
  python puml_validator_master.py --directory ./diagrams --report validation_report.json

  # Validate current epic
  python puml_validator_master.py --epic
        """
    )

    parser.add_argument('path', nargs='?', help='File or directory to validate')
    parser.add_argument('--directory', help='Directory to validate (alternative to path)')
    parser.add_argument('--epic', action='store_true', help='Validate current epic directory')
    parser.add_argument('--fix', action='store_true', help='Auto-fix common errors')
    parser.add_argument('--recursive', action='store_true', help='Process directory recursively')
    parser.add_argument('--report', help='Generate JSON report to file')
    parser.add_argument('--plantuml-jar', help='Path to PlantUML JAR file for rendering validation')
    parser.add_argument('--pattern', default='*.puml', help='File pattern to match (default: *.puml)')

    args = parser.parse_args()

    # Initialize validator
    validator = PlantUMLMasterValidator(
        plantuml_jar=args.plantuml_jar,
        auto_fix=args.fix
    )

    path = Path(args.directory or args.path or '.')
    if args.epic or args.directory or path.is_dir():
        if not path.is_dir():
            parser.error(f"Directory does not exist: {path}")
        results = validator.validate_directory(str(path), args.pattern, args.epic or args.recursive)
    else:
        files = [str(path)] if path.is_file() else sorted(glob.glob(str(path), recursive=args.recursive))
        checked = [validator.validate_file(f) for f in files if os.path.isfile(f)]
        results = {
            'results': checked,
            'files_validated': len(checked),
            'all_valid': bool(checked) and all(r['valid'] for r in checked),
        }

    print(f"Validated {results['files_validated']} files")
    for result in results['results']:
        status = 'OK' if result['valid'] else 'ERROR'
        print(f"  {status} {result['file']}")
        for error in result['errors']:
            print(f"    {error}")
        for warning in result['warnings']:
            print(f"    {warning}")

    if args.report:
        validator.generate_report(results, args.report)
        print(f"Report saved to: {args.report}")
    if not results['files_validated']:
        print("No matching diagrams found.", file=sys.stderr)
    return 0 if results['all_valid'] else 1


if __name__ == '__main__':
    sys.exit(main())
