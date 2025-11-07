import re
import os

files_to_fix = [
    'terms-of-service/Tos.jsx',
    'privacy-policy/PrivacyPolicy.jsx',
    'refund-policy/RefundPolicy.jsx',
    'imprint/Imprint.jsx'
]

# Dark Mode Color Scheme
DARK_MODE_COLORS = {
    # Backgrounds - make them dark
    "background: '#0d6efd'": "background: '#1e3a8a'",  # Dark blue
    "background: '#198754'": "background: '#065f46'",  # Dark green
    "background: '#ffc107'": "background: '#92400e'",  # Dark yellow/brown
    "background: '#f8d7da'": "background: '#7f1d1d'",  # Dark red
    "background: '#dc3545'": "background: '#7f1d1d'",  # Dark red
    
    # Text colors - light for dark backgrounds
    "color: '#2d3748'": "color: '#e5e7eb'",  # Light gray text
    "color: '#000000'": "color: '#f3f4f6'",  # Light gray text
    "color: '#721c24'": "color: '#fecaca'",  # Light red text
    "color: '#856404'": "color: '#fef3c7'",  # Light yellow text
    
    # Border colors
    "border: '2px solid #17a2b8'": "border: '2px solid #0891b2'",
    "border: '2px solid #ffc107'": "border: '2px solid #d97706'",
    "border: '2px solid #dc3545'": "border: '2px solid #dc2626'",
    "border: '2px solid #28a745'": "border: '2px solid #16a34a'",
}

def fix_colors(content):
    """Replace all colors with dark mode equivalents"""
    for old, new in DARK_MODE_COLORS.items():
        if old in content:
            count = content.count(old)
            content = content.replace(old, new)
            print(f"  [OK] {old} -> {new} ({count}x)")
    return content

print("="*60)
print("CONVERTING ALL LEGAL PAGES TO DARK MODE")
print("="*60)

for filepath in files_to_fix:
    full_path = filepath
    
    if not os.path.exists(full_path):
        print(f"\n[SKIP] {filepath} not found")
        continue
    
    print(f"\n[FIXING] {filepath}")
    
    with open(full_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Fix colors
    content = fix_colors(content)
    
    # Write back if changed
    if content != original_content:
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  [DONE] File updated!")
    else:
        print(f"  [INFO] No changes needed")

print("\n" + "="*60)
print("DARK MODE CONVERSION COMPLETE!")
print("="*60)

