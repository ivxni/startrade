import json

# Load all files
with open('en.json', 'r', encoding='utf-8') as f:
    en = json.load(f)

with open('STARTRADE_LEGAL_EN.json', 'r', encoding='utf-8') as f:
    tos = json.load(f)

with open('STARTRADE_PRIVACY_EN.json', 'r', encoding='utf-8') as f:
    priv = json.load(f)

with open('STARTRADE_REFUND_IMPRINT_EN.json', 'r', encoding='utf-8') as f:
    ref = json.load(f)

# Merge
en.update(tos)
en.update(priv)
en.update(ref)

# Save
with open('en.json', 'w', encoding='utf-8') as f:
    json.dump(en, f, indent=2, ensure_ascii=False)

print("[OK] Successfully updated en.json with StarTrade legal pages")
print("  - Terms of Service")
print("  - Privacy Policy")
print("  - Refund Policy")
print("  - Imprint")

