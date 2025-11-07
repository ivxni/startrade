import re

# Replace inline styles with CSS classes
def convert_tos():
    with open('terms-of-service/Tos.jsx', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace all colored boxes with proper classes
    # Warning boxes (red)
    content = re.sub(
        r'<div style=\{\{ background: [^}]+#7f1d1d[^}]+ \}\}>',
        f'<div className={{styles.Tos__warningBox}}>',
        content
    )
    
    # Info boxes (gray) - all non-red boxes
    content = re.sub(
        r'<div style=\{\{ background: [^}]+#374151[^}]+ \}\}>',
        f'<div className={{styles.Tos__infoBox}}>',
        content
    )
    
    # Remove inline color styles from h3, p, etc inside boxes
    content = re.sub(r' style=\{\{ color: \'#[a-fA-F0-9]+\'[^}]*\}\}', '', content)
    content = re.sub(r' style=\{\{ [^}]*color: \'#[a-fA-F0-9]+\'[^}]*\}\}', '', content)
    
    with open('terms-of-service/Tos.jsx', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("[OK] Tos.jsx updated")

def convert_privacy():
    with open('privacy-policy/PrivacyPolicy.jsx', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace boxes
    content = re.sub(
        r'<div style=\{\{ background: [^}]+#7f1d1d[^}]+ \}\}>',
        f'<div className={{styles.PrivacyPolicy__warningBox}}>',
        content
    )
    
    content = re.sub(
        r'<div style=\{\{ background: [^}]+#374151[^}]+ \}\}>',
        f'<div className={{styles.PrivacyPolicy__infoBox}}>',
        content
    )
    
    # Remove inline styles
    content = re.sub(r' style=\{\{ color: \'#[a-fA-F0-9]+\'[^}]*\}\}', '', content)
    content = re.sub(r' style=\{\{ [^}]*color: \'#[a-fA-F0-9]+\'[^}]*\}\}', '', content)
    
    with open('privacy-policy/PrivacyPolicy.jsx', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("[OK] PrivacyPolicy.jsx updated")

def convert_refund():
    with open('refund-policy/RefundPolicy.jsx', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace boxes
    content = re.sub(
        r'<div style=\{\{ background: [^}]+#7f1d1d[^}]+ \}\}>',
        f'<div className={{styles.RefundPolicy__warningBox}}>',
        content
    )
    
    content = re.sub(
        r'<div style=\{\{ background: [^}]+#374151[^}]+ \}\}>',
        f'<div className={{styles.RefundPolicy__infoBox}}>',
        content
    )
    
    # Remove inline styles
    content = re.sub(r' style=\{\{ color: \'#[a-fA-F0-9]+\'[^}]*\}\}', '', content)
    content = re.sub(r' style=\{\{ [^}]*color: \'#[a-fA-F0-9]+\'[^}]*\}\}', '', content)
    
    with open('refund-policy/RefundPolicy.jsx', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("[OK] RefundPolicy.jsx updated")

def convert_imprint():
    with open('imprint/Imprint.jsx', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace boxes
    content = re.sub(
        r'<div style=\{\{ background: [^}]+#7f1d1d[^}]+ \}\}>',
        f'<div className={{styles.Imprint__warningBox}}>',
        content
    )
    
    content = re.sub(
        r'<div style=\{\{ background: [^}]+#374151[^}]+ \}\}>',
        f'<div className={{styles.Imprint__infoBox}}>',
        content
    )
    
    # Remove inline styles
    content = re.sub(r' style=\{\{ color: \'#[a-fA-F0-9]+\'[^}]*\}\}', '', content)
    content = re.sub(r' style=\{\{ [^}]*color: \'#[a-fA-F0-9]+\'[^}]*\}\}', '', content)
    
    with open('imprint/Imprint.jsx', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("[OK] Imprint.jsx updated")

print("="*60)
print("CONVERTING INLINE STYLES TO CSS CLASSES")
print("="*60)
convert_tos()
convert_privacy()
convert_refund()
convert_imprint()
print("="*60)
print("DONE! Now add the CSS classes to the other SCSS files")
print("="*60)

