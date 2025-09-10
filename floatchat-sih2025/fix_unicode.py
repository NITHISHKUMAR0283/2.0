#!/usr/bin/env python3
"""
Fix Unicode characters in test_llm_accuracy_comprehensive.py
"""

import re

def fix_unicode():
    # Read the file
    with open('test_llm_accuracy_comprehensive.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Define replacements for common Unicode characters
    replacements = {
        '✓': '+',
        '✗': '-',
        '❌': 'X',
        '⚠️': 'WARNING',
        '🔧': 'FIX',
        '📊': 'DATA',
        '•': '-',
        '°': ' deg',
        '±': '+/-',
        '→': '->',
        '←': '<-',
        '↑': '^',
        '↓': 'v',
        '…': '...',
        '–': '-',
        '—': '--',
        '"': '"',
        '"': '"',
        ''': "'",
        ''': "'",
        '€': 'EUR',
        '£': 'GBP',
        '¥': 'YEN',
        '¢': 'CENT',
        '®': '(R)',
        '©': '(C)',
        '™': '(TM)',
        '§': 'SECTION',
        '¶': 'PARAGRAPH',
        '†': '+',
        '‡': '++',
        '‰': 'per mille',
        '‱': 'per 10k'
    }
    
    # Apply replacements
    for unicode_char, replacement in replacements.items():
        content = content.replace(unicode_char, replacement)
    
    # Remove any remaining non-ASCII characters
    content = re.sub(r'[^\x00-\x7F]', '?', content)
    
    # Write back
    with open('test_llm_accuracy_comprehensive.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("Fixed Unicode characters in test_llm_accuracy_comprehensive.py")

if __name__ == "__main__":
    fix_unicode()