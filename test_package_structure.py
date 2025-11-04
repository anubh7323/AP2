#!/usr/bin/env python3
"""Test script to validate the AP2 package structure.

This script verifies that the package structure is correct and all
necessary __init__.py files are in place.
"""

import ast
import sys
from pathlib import Path


def test_file_exists(filepath: Path, description: str) -> bool:
    """Test if a file exists."""
    if filepath.exists():
        print(f'✓ {description}: {filepath}')
        return True
    print(f'✗ {description} missing: {filepath}')
    return False


def test_file_syntax(filepath: Path) -> bool:
    """Test if a Python file has valid syntax."""
    try:
        with open(filepath, encoding='utf-8') as f:
            ast.parse(f.read())
        print(f'  ✓ Valid Python syntax')
        return True
    except SyntaxError as e:
        print(f'  ✗ Syntax error: {e}')
        return False


def test_exports(filepath: Path, expected_exports: list[str]) -> bool:
    """Test if a file exports expected names."""
    try:
        with open(filepath, encoding='utf-8') as f:
            tree = ast.parse(f.read())
        
        # Find __all__ definition
        all_names = None
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == '__all__':
                        if isinstance(node.value, ast.List):
                            all_names = [
                                elt.value for elt in node.value.elts
                                if isinstance(elt, ast.Constant)
                            ]
        
        if all_names is None:
            print(f'  ℹ No __all__ defined')
            return True
        
        missing = set(expected_exports) - set(all_names)
        if missing:
            print(f'  ✗ Missing exports: {missing}')
            return False
        
        print(f'  ✓ All expected exports present ({len(all_names)} total)')
        return True
    except Exception as e:
        print(f'  ✗ Error checking exports: {e}')
        return False


def main() -> int:
    """Run all package structure tests."""
    print('Testing AP2 Package Structure')
    print('=' * 50)
    
    src_dir = Path('src')
    all_passed = True
    
    # Test main package __init__.py
    print('\n1. Main package initialization:')
    ap2_init = src_dir / 'ap2' / '__init__.py'
    if test_file_exists(ap2_init, 'ap2/__init__.py'):
        all_passed &= test_file_syntax(ap2_init)
        all_passed &= test_exports(ap2_init, ['__version__'])
    else:
        all_passed = False
    
    # Test types subpackage __init__.py
    print('\n2. Types subpackage initialization:')
    types_init = src_dir / 'ap2' / 'types' / '__init__.py'
    expected_types_exports = [
        'ContactAddress',
        'CartMandate',
        'IntentMandate',
        'PaymentMandate',
        'PaymentRequest',
        'PaymentResponse',
    ]
    if test_file_exists(types_init, 'ap2/types/__init__.py'):
        all_passed &= test_file_syntax(types_init)
        all_passed &= test_exports(types_init, expected_types_exports)
    else:
        all_passed = False
    
    # Test all module files
    print('\n3. Module files:')
    modules = [
        'ap2/types/contact_picker.py',
        'ap2/types/mandate.py',
        'ap2/types/payment_request.py',
    ]
    
    for module in modules:
        module_path = src_dir / module
        if test_file_exists(module_path, module):
            all_passed &= test_file_syntax(module_path)
        else:
            all_passed = False
    
    # Summary
    print('\n' + '=' * 50)
    if all_passed:
        print('✓ All package structure tests PASSED')
        return 0
    print('✗ Some tests FAILED')
    return 1


if __name__ == '__main__':
    sys.exit(main())
