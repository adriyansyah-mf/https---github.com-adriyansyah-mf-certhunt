#!/usr/bin/env python3
"""Fix indentation issues in TSX files after Fragment replacement"""

import os
import re

def fix_indentation(file_path):
    """Fix indentation issues"""
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    original_lines = lines[:]
    fixed_lines = []

    for i, line in enumerate(lines):
        # Fix improperly indented <div> tags
        if re.match(r'^\s*<div>\s*$', line):
            # Check previous line indentation
            if i > 0:
                prev_line = lines[i-1]
                # Get indentation from previous line
                prev_indent = len(prev_line) - len(prev_line.lstrip())
                # Apply same indentation + 2 spaces if it's continuation
                if ') : (' in prev_line or 'isLoggedIn ? (' in prev_line:
                    new_indent = prev_indent + 2
                    line = ' ' * new_indent + '<div>\n'

        # Fix improperly indented </div> tags
        if re.match(r'^\s*</div>\s*$', line):
            # Check next line indentation
            if i < len(lines) - 1:
                next_line = lines[i+1]
                # Get indentation from next line
                next_indent = len(next_line) - len(next_line.lstrip())
                # Match next line indentation if it's continuation
                if ') : (' in lines[i-1] or ')' in next_line or ')}' in next_line:
                    line = ' ' * next_indent + '</div>\n'

        fixed_lines.append(line)

    if fixed_lines != original_lines:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(fixed_lines)
        print(f"Fixed indentation: {file_path}")
        return True
    return False

def main():
    frontend_dir = 'frontend/src'
    fixed_count = 0

    for root, dirs, files in os.walk(frontend_dir):
        for file in files:
            if file.endswith('.tsx'):
                file_path = os.path.join(root, file)
                if fix_indentation(file_path):
                    fixed_count += 1

    print(f"\nFixed {fixed_count} files")

if __name__ == '__main__':
    main()
