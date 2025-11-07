import re
import os

files_to_fix = [
    'terms-of-service/Tos.jsx',
    'privacy-policy/PrivacyPolicy.jsx',
    'refund-policy/RefundPolicy.jsx',
    'imprint/Imprint.jsx'
]

# Dark gray for text
DARK_GRAY = '#2d3748'

# Pattern to find style={{color: '#...'}}
# We'll replace ANY light color with dark gray

def fix_light_colors(content):
    """Replace light colored text with dark gray"""
    
    # Find all inline color styles
    pattern = r"(style=\{\{[^}]*color:\s*')([^']+)(')"
    
    def replace_color(match):
        prefix = match.group(1)
        color = match.group(2)
        suffix = match.group(3)
        
        # If it's already dark or we want to keep it, skip
        # Keep dark red (#721c24) for red warning boxes
        if color in ['#721c24', '#dc3545', '#000000', '#2d3748', '#333', '#666']:
            return match.group(0)
        
        # Replace with dark gray
        print(f"  Replacing color: {color} -> {DARK_GRAY}")
        return f"{prefix}{DARK_GRAY}{suffix}"
    
    return re.sub(pattern, replace_color, content)

for filepath in files_to_fix:
    full_path = filepath
    
    if not os.path.exists(full_path):
        print(f"[SKIP] {filepath} not found")
        continue
    
    print(f"\n[FIXING] {filepath}")
    
    with open(full_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix colors
    new_content = fix_light_colors(content)
    
    # Write back if changed
    if new_content != content:
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  [OK] Fixed!")
    else:
        print(f"  [OK] No light colors found")

print("\n[DONE] All light colors replaced with dark gray!")

