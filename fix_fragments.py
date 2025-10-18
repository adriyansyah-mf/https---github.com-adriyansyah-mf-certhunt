#!/usr/bin/env python3
"""Fix JSX Fragment syntax in all TSX files"""

import os
import re

def fix_fragments(file_path):
    """Replace JSX Fragments with div elements"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content

    # Replace <> with <div>
    content = re.sub(r'return \(\s*<>', 'return (\n    <div>', content)
    content = re.sub(r'^\s*<>\s*$', '    <div>', content, flags=re.MULTILINE)

    # Replace </> with </div>
    content = re.sub(r'</>\s*\);', '</div>\n  );', content)
    content = re.sub(r'^\s*</>\s*$', '    </div>', content, flags=re.MULTILINE)

    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Fixed: {file_path}")
        return True
    return False

def main():
    frontend_dir = 'frontend/src'
    fixed_count = 0

    for root, dirs, files in os.walk(frontend_dir):
        for file in files:
            if file.endswith('.tsx'):
                file_path = os.path.join(root, file)
                if fix_fragments(file_path):
                    fixed_count += 1

    print(f"\nFixed {fixed_count} files")

if __name__ == '__main__':
    main()
