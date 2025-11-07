import re

files = [
    'terms-of-service/Tos.jsx',
    'privacy-policy/PrivacyPolicy.jsx',
    'refund-policy/RefundPolicy.jsx',
    'imprint/Imprint.jsx'
]

# Simple replacements using existing SCSS variables
# Gray: $gray-800 (#262626) - dark background
# Danger: $danger (#d83b01) - red warning
# Text: $gray-300 (#d4d4d4) - light gray text

replacements = {
    # Backgrounds
    "background: '#374151'": "background: 'rgba(38, 38, 38, 0.6)'",  # $gray-800 with opacity
    "background: '#7f1d1d'": "background: 'rgba(216, 59, 1, 0.15)'",  # $danger with low opacity
    
    # Borders
    "border: '2px solid #6b7280'": "border: '1px solid #404040'",  # $gray-700
    "border: '2px solid #dc2626'": "border: '2px solid #d83b01'",  # $danger
    
    # Text colors - all to $gray-300
    "color: '#e5e7eb'": "color: '#d4d4d4'",  # $gray-300
    "color: '#f3f4f6'": "color: '#d4d4d4'",  # $gray-300
    "color: '#fecaca'": "color: '#d4d4d4'",  # $gray-300 (even for red boxes)
    "color: '#d1d5db'": "color: '#d4d4d4'",  # $gray-300
}

for filepath in files:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        for old, new in replacements.items():
            if old in content:
                count = content.count(old)
                content = content.replace(old, new)
                print(f"  [{filepath}] {old} -> {new} ({count}x)")
        
        if content != original:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  [OK] {filepath} updated\n")
        else:
            print(f"  [SKIP] {filepath} no changes\n")
            
    except Exception as e:
        print(f"  [ERROR] {filepath}: {e}\n")

print("\n[DONE] All files use SCSS-compatible colors now!")
print("Colors match your existing design system:")
print("  - Gray boxes: rgba($gray-800, 0.6)")
print("  - Red boxes: rgba($danger, 0.15)")
print("  - Text: $gray-300")
print("  - Borders: $gray-700 / $danger")

