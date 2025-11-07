import re
import os

files_to_fix = [
    'terms-of-service/Tos.jsx',
    'privacy-policy/PrivacyPolicy.jsx',
    'refund-policy/RefundPolicy.jsx',
    'imprint/Imprint.jsx'
]

# Neutral gray scheme - keep red, make everything else gray
NEUTRAL_COLORS = {
    # Blue boxes -> Dark gray
    "background: '#1e3a8a'": "background: '#374151'",
    
    # Green boxes -> Dark gray
    "background: '#065f46'": "background: '#374151'",
    
    # Yellow/Brown boxes -> Dark gray
    "background: '#92400e'": "background: '#374151'",
    
    # Red boxes -> KEEP (already dark red #7f1d1d)
    # "background: '#7f1d1d'": "background: '#7f1d1d'",  # NO CHANGE
    
    # Borders - all to gray except red
    "border: '2px solid #0891b2'": "border: '2px solid #6b7280'",
    "border: '2px solid #d97706'": "border: '2px solid #6b7280'",
    # Red border stays
    # "border: '2px solid #dc2626'": "border: '2px solid #dc2626'",  # NO CHANGE
    
    # Yellow text -> gray
    "color: '#fef3c7'": "color: '#d1d5db'",
}

def fix_colors(content):
    """Replace colored boxes with neutral gray, keep red"""
    for old, new in NEUTRAL_COLORS.items():
        if old in content:
            count = content.count(old)
            content = content.replace(old, new)
            print(f"  [OK] {old} -> {new} ({count}x)")
    return content

print("="*60)
print("MAKING LEGAL PAGES NEUTRAL GRAY (KEEPING RED)")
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
print("NEUTRAL GRAY CONVERSION COMPLETE!")
print("  - Red boxes: KEPT")
print("  - All other boxes: Neutral dark gray")
print("="*60)

