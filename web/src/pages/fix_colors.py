import re
import os

# Color replacements - old (light) to new (dark/readable)
color_map = {
    # Light blue backgrounds -> darker
    "background: '#d1ecf1'": "background: '#0d6efd'",
    "background: '#d4edda'": "background: '#198754'",
    
    # Light yellow/warning -> darker
    "background: '#fff3cd'": "background: '#ffc107'",
    
    # Light red stays same (already ok)
    # "background: '#f8d7da'": "background: '#dc3545'",
    
    # Text colors - make them white/light for dark backgrounds
    "color: '#0c5460'": "color: '#ffffff'",
    "color: '#155724'": "color: '#ffffff'",
    "color: '#856404'": "color: '#000000'",  # Black for yellow bg
    # "color: '#721c24'": stays same (already dark on light bg)
}

files_to_fix = [
    'terms-of-service/Tos.jsx',
    'privacy-policy/PrivacyPolicy.jsx',
    'refund-policy/RefundPolicy.jsx',
    'imprint/Imprint.jsx'
]

for filepath in files_to_fix:
    full_path = filepath
    
    if not os.path.exists(full_path):
        print(f"[SKIP] {filepath} not found")
        continue
    
    print(f"[FIXING] {filepath}")
    
    with open(full_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Apply replacements
    for old_color, new_color in color_map.items():
        count = content.count(old_color)
        if count > 0:
            content = content.replace(old_color, new_color)
            print(f"  - Replaced '{old_color}' -> '{new_color}' ({count} times)")
    
    # Write back
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  [OK] {filepath}")

print("\n[DONE] All colors fixed!")

