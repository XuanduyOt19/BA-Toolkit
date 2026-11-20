#!/usr/bin/env python3
# Adapted from osp-plantuml-validator with BA project paths. See THIRD_PARTY.md.
"""
Comprehensive PlantUML Validator
Sử dụng các thư viện Python để validate PlantUML toàn diện
"""

import os
import sys
import re

if __package__:
    from .render_check import render_check
else:
    from render_check import render_check
import json
from typing import List, Dict, Tuple, Optional

class PlantUMLValidator:
    """Validator toàn diện cho file PlantUML"""

    def __init__(self, plantuml_jar_path: Optional[str] = None):
        """
        Khởi tạo validator
        :param plantuml_jar_path: Đường dẫn đến file plantuml.jar (nếu có)
        """
        self.plantuml_jar = plantuml_jar_path
        self.errors = []
        self.warnings = []

    def validate_file(self, file_path: str) -> Dict:
        """
        Validate file PlantUML
        :param file_path: Đường dẫn file cần validate
        :return: Dict chứa kết quả validation
        """
        self.errors = []
        self.warnings = []

        result = {
            'file': file_path,
            'valid': True,
            'errors': [],
            'warnings': [],
            'diagram_type': None,
            'statistics': {}
        }

        try:
            # Đọc file
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 1. Kiểm tra cấu trúc cơ bản
            self._check_basic_structure(content)

            # 2. Kiểm tra syntax PlantUML
            self._check_plantuml_syntax(content)

            # 3. Kiểm tra logic diagram
            self._check_diagram_logic(content)

            # 4. Kiểm tra theo loại diagram
            diagram_type = self._detect_diagram_type(content)
            result['diagram_type'] = diagram_type

            if diagram_type == 'crud':
                self._check_crud_matrix(content)
            elif diagram_type == 'erd':
                self._check_erd(content)
            elif diagram_type == 'activity':
                self._check_activity(content)
            elif diagram_type == 'usecase':
                self._check_usecase(content)

            # 5. Thống kê
            result['statistics'] = self._get_statistics(content)

            # 6. Thử render với PlantUML (nếu có)
            if self.plantuml_jar:
                render_result = render_check(content, self.plantuml_jar, file_path)
                if not render_result['success']:
                    self.errors.extend(render_result['errors'])

            result['errors'] = self.errors
            result['warnings'] = self.warnings
            result['valid'] = len(self.errors) == 0

        except Exception as e:
            result['valid'] = False
            result['errors'].append(f"Error reading file: {str(e)}")

        return result

    def _check_basic_structure(self, content: str):
        """Kiểm tra cấu trúc cơ bản"""
        if not content.strip():
            self.errors.append("File is empty")
            return

        if '@startuml' not in content:
            self.errors.append("Missing @startuml tag")

        if '@enduml' not in content:
            self.errors.append("Missing @enduml tag")

        # Kiểm tra trật tự
        start_idx = content.find('@startuml')
        end_idx = content.find('@enduml')

        if start_idx > end_idx and end_idx != -1:
            self.errors.append("@enduml appears before @startuml")

    def _check_plantuml_syntax(self, content: str):
        """Kiểm tra syntax PlantUML"""
        lines = content.split('\n')

        for i, line in enumerate(lines, 1):
            line = line.strip()

            # Bỏ qua comment và dòng trống
            if not line or line.startswith("'") or line.startswith("!"):
                continue

            # Kiểm tra các lỗi phổ biến
            if '* **' in line:
                self.errors.append(f"Line {i}: Double asterisk error - {line}")

            # Kiểm tra entity definition
            if 'entity "' in line and not line.endswith('}'):
                # Kiểm tra xem có mở bracket đóng không
                if '{' in line and '}' not in line:
                    # Tìm dòng đóng
                    found_close = False
                    for j in range(i, len(lines)):
                        if '}' in lines[j]:
                            found_close = True
                            break
                    if not found_close:
                        self.errors.append(f"Line {i}: Unclosed entity definition")

            # Kiểm tra relationship syntax
            if '--' in line and '---' in line:
                self.warnings.append(f"Line {i}: Using --- instead of -- for relationship")

    def _check_diagram_logic(self, content: str):
        """Kiểm tra logic của diagram"""
        # Kiểm tra undefined references
        object_definitions = {}

        # Tìm tất cả object definitions
        obj_pattern = r'(?:object|entity|actor|class)\s+"([^"]+)"\s+as\s+(\w+)'
        for match in re.finditer(obj_pattern, content):
            name, alias = match.groups()
            object_definitions[alias] = name

        # Tìm tất cả references
        ref_pattern = r'(\w+)\s*[-.>]+\s*\w+'
        for match in re.finditer(ref_pattern, content):
            parts = match.group().split()
            if len(parts) >= 2:
                from_obj = parts[0].strip()
                # Kiểm tra tra undefined references
                if from_obj not in object_definitions and from_obj not in ['note', 'legend', 'title', 'skinparam']:
                    self.warnings.append(f"Possible undefined reference: {from_obj}")

    def _detect_diagram_type(self, content: str) -> str:
        """Phát hiện loại diagram"""
        content_lower = content.lower()

        if 'crud' in content_lower or '| entity / use case |' in content_lower:
            return 'crud'
        elif 'entity "' in content and ('<<pk>>' in content_lower or '<<fk>>' in content_lower):
            return 'erd'
        elif 'activity' in content_lower or 'if ' in content_lower or 'while' in content_lower:
            return 'activity'
        elif 'usecase' in content_lower or 'actor' in content:
            return 'usecase'
        elif 'class ' in content and '{' in content:
            return 'class'
        else:
            return 'other'

    def _check_crud_matrix(self, content: str):
        """Kiểm tra CRUD matrix format"""
        # Kiểm tra table format
        if '|' in content:
            lines = content.split('\n')
            table_started = False
            header_found = False

            for line in lines:
                if 'note as' in line and 'CRUD' in line.upper():
                    table_started = True
                    continue

                if not table_started:
                    continue

                if 'Entity / Use Case' in line:
                    header_found = True
                    continue

                if header_found and '|' in line:
                    # Kiểm tra số cột
                    cols = [c.strip() for c in line.split('|') if c.strip()]
                    if len(cols) < 2:
                        self.warnings.append("CRUD matrix row has insufficient columns")

                    # Kiểm tra giá trị CRUD
                    if len(cols) > 1:
                        for i in range(1, len(cols)):
                            value = cols[i].upper()
                            if value and value not in ['C', 'R', 'U', 'D', '-', 'C R', 'R U', 'C R U']:
                                self.warnings.append(f"Invalid CRUD value: {value}")

                if 'end note' in line:
                    break

    def _check_erd(self, content: str):
        """Kiểm tra ERD specifics"""
        # Kiểm tra PK/FK notation
        pk_count = 0
        fk_count = 0

        for line in content.split('\n'):
            if '<<PK>>' in line:
                pk_count += 1
            elif '<<FK>>' in line:
                fk_count += 1

        if pk_count == 0:
            self.warnings.append("No Primary Keys found in ERD")

        # Kiểm tra foreign key references
        entity_pattern = r'entity\s+"([^"]+)"\s+as\s+(\w+)'
        entities = {}

        for match in re.finditer(entity_pattern, content):
            name, alias = match.groups()
            entities[alias] = {'name': name, 'pks': [], 'fks': []}

        # Extract PKs and FKs
        current_entity = None
        for line in content.split('\n'):
            if 'entity ' in line and ' as ' in line:
                match = re.search(r'as\s+(\w+)', line)
                if match:
                    current_entity = match.group(1)
            elif current_entity and '<<PK>>' in line:
                field_match = re.search(r'\*([^:]+):', line)
                if field_match:
                    entities[current_entity]['pks'].append(field_match.group(1).strip())
            elif current_entity and '<<FK>>' in line:
                field_match = re.search(r'\*([^:]+):', line)
                if field_match:
                    entities[current_entity]['fks'].append(field_match.group(1).strip())

    def _check_activity(self, content: str):
        """Kiểm tra activity diagram"""
        # Kiểm tra if/endif pairs
        if_count = content.count('if ')
        endif_count = content.count('endif')

        if if_count != endif_count:
            self.errors.append(f"Mismatched if/endif blocks: {if_count} if, {endif_count} endif")

    def _check_usecase(self, content: str):
        """Kiểm tra use case diagram"""
        actors = []
        usecases = []

        for line in content.split('\n'):
            if 'actor ' in line:
                match = re.search(r'actor\s+"([^"]+)"', line)
                if match:
                    actors.append(match.group(1))
            elif 'usecase ' in line:
                match = re.search(r'usecase\s+"([^"]+)"', line)
                if match:
                    usecases.append(match.group(1))

        if len(actors) == 0 and 'actor' in content.lower():
            self.warnings.append("No actors defined in use case diagram")

        if len(usecases) == 0 and 'usecase' in content.lower():
            self.warnings.append("No use cases defined")

    def _get_statistics(self, content: str) -> Dict:
        """Lấy thống kê về diagram"""
        stats = {
            'lines': len(content.split('\n')),
            'entities': len(re.findall(r'entity\s+"', content)),
            'objects': len(re.findall(r'object\s+"', content)),
            'actors': len(re.findall(r'actor\s+"', content)),
            'relationships': len(re.findall(r'--|->|<-|\.\.', content)),
            'notes': len(re.findall(r'note\s+', content)),
            'themes': len(re.findall(r'!theme', content))
        }
        return stats


def main():
    """Main function để chạy validator"""
    import glob
    import argparse

    # Parse command line arguments
    parser = argparse.ArgumentParser(description='PlantUML Comprehensive Validator')
    parser.add_argument('--project-path', type=str, default=None,
                        help='Đường dẫn đến thư mục epic (ví dụ: ba/ORD/EP-ORD-001_QuanLyDonHang)')
    parser.add_argument('--project-code', type=str, default=None,
                        help='Mã phân hệ/dự án (ví dụ: ORD, CRM, INV, v.v.)')
    parser.add_argument('--epic-code', type=str, default=None,
                        help='Mã epic (ví dụ: EP-ORD-001_QuanLyDonHang)')
    args = parser.parse_args()

    # Tìm tất cả file .puml trong epic directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Keep the older installation layout as a fallback for project codes.
    legacy_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_dir))))
    base_dir = os.getcwd() if os.path.isdir('ba') else legacy_root

    # Xác định đường dẫn epic
    if args.project_path:
        # Sử dụng đường dẫn đầy đủ được cung cấp
        epic_path = args.project_path if os.path.isdir(args.project_path) else os.path.join(base_dir, args.project_path)
        pattern = os.path.join(epic_path, "**", "*.puml")
    elif args.project_code and args.epic_code:
        # Sử dụng mã dự án và mã epic
        pattern = os.path.join(base_dir, "ba", args.project_code, args.epic_code, "**", "*.puml")
    else:
        # Fallback: lấy từ environment variable hoặc sử dụng giá trị mặc định
        project_code = os.environ.get('BA_PROJECT_CODE', 'ORD')
        epic_code = os.environ.get('BA_EPIC_CODE', 'EP-ORD-001_QuanLyDonHang')
        pattern = os.path.join(base_dir, "ba", project_code, epic_code, "**", "*.puml")

    puml_files = sorted(f for f in glob.glob(pattern, recursive=True) if os.path.isfile(f))

    # Debug
    print(f"Current dir: {current_dir}")
    print(f"Base dir: {base_dir}")
    print(f"Pattern: {pattern}")
    print(f"Files found: {puml_files}")

    print("PlantUML Comprehensive Validator")
    print("=" * 50)

    # Kiểm tra PlantUML jar
    plantuml_jar = None
    possible_paths = [
        "plantuml.jar",
        os.path.expanduser("~/plantuml.jar"),
        "/usr/local/bin/plantuml.jar"
    ]

    for path in possible_paths:
        if os.path.exists(path):
            plantuml_jar = path
            print(f"Found PlantUML JAR: {plantuml_jar}")
            break

    if not plantuml_jar:
        print("Warning: PlantUML JAR not found. Render validation will be skipped.")
        print("Download from: https://plantuml.com/download")

    print(f"\nFound {len(puml_files)} .puml files to validate\n")

    validator = PlantUMLValidator(plantuml_jar)
    all_valid = bool(puml_files)

    for file_path in puml_files:
        print(f"Validating: {os.path.basename(file_path)}")
        result = validator.validate_file(file_path)

        print(f"  Type: {result['diagram_type']}")
        print(f"  Statistics: {result['statistics']}")

        if result['errors']:
            print("  [ERRORS]")
            for error in result['errors']:
                print(f"    - {error}")
            all_valid = False

        if result['warnings']:
            print("  [WARNINGS]")
            for warning in result['warnings']:
                print(f"    - {warning}")

        if result['valid']:
            print("  [OK] Valid PlantUML file")

        print()

    if all_valid:
        print("[SUCCESS] All PlantUML files are valid!")
    else:
        print("[FAILED] Some files have errors that need to be fixed.")

    # Xuất báo cáo JSON
    report = {
        'timestamp': str(datetime.now()),
        'plantuml_jar_found': plantuml_jar is not None,
        'files_validated': len(puml_files),
        'all_valid': all_valid
    }

    report_file = 'validation_report.json'
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)

    print(f"\nValidation report saved to: {report_file}")
    return 0 if all_valid else 1


if __name__ == "__main__":
    from datetime import datetime
    sys.exit(main())
