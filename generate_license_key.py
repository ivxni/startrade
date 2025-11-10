"""
License Key Generator for StarTrade

This script generates license keys and saves them to the MongoDB database.
Can be used for testing or creating keys for customers.

Usage:
    python generate_license_key.py
    
    Or with custom parameters:
    python generate_license_key.py --type PRO --duration 365 --count 10
"""

import secrets
import string
import asyncio
from datetime import datetime
import argparse
import sys

try:
    from motor.motor_asyncio import AsyncIOMotorClient
    from beanie import init_beanie, Document
    from pydantic import Field
    from backend.models.license import License
    from backend.config import get_settings
except ImportError as e:
    print(f"ERROR: Missing required packages: {e}")
    print("\nPlease install backend requirements:")
    print("  cd backend")
    print("  pip install -r requirements.txt")
    sys.exit(1)


def generate_license_key(license_type: str) -> str:
    """Generate a unique license key in format: STARTRADE-TYPE-RANDOMCODE"""
    type_code = license_type.upper()[:4]
    random_code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))
    return f"STARTRADE-{type_code}-{random_code}"


async def init_database():
    """Initialize database connection"""
    settings = get_settings()
    
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    database = client[settings.MONGODB_DB_NAME]
    
    await init_beanie(
        database=database,
        document_models=[License]
    )
    
    print(f"✅ Connected to MongoDB: {settings.MONGODB_DB_NAME}")
    return client


async def generate_keys(license_type: str, duration_days: int, price: float, count: int):
    """
    Generate license keys and save to database
    
    Args:
        license_type: Type of license (TRIAL, BASIC, PRO, PREMIUM)
        duration_days: How many days the license is valid
        price: Price of the license (0 for free/test keys)
        count: Number of keys to generate
    """
    print("\n" + "="*60)
    print("GENERATING LICENSE KEYS")
    print("="*60)
    print(f"Type: {license_type}")
    print(f"Duration: {duration_days} days")
    print(f"Price: ${price}")
    print(f"Count: {count}")
    print("="*60 + "\n")
    
    client = await init_database()
    
    generated_keys = []
    
    try:
        for i in range(count):
            key = generate_license_key(license_type)
            
            # Create license document
            license_doc = License(
                license_key=key,
                duration_days=duration_days,
                license_type=license_type,
                price=price,
                is_used=False,
                created_at=datetime.utcnow()
            )
            
            # Save to database
            await license_doc.insert()
            
            generated_keys.append(key)
            print(f"[{i+1}/{count}] Generated: {key}")
        
        print("\n" + "="*60)
        print("✅ ALL KEYS GENERATED SUCCESSFULLY!")
        print("="*60)
        print("\nGenerated Keys:")
        print("-" * 60)
        for key in generated_keys:
            print(f"  {key}")
        print("-" * 60)
        
        # Save to file
        filename = f"license_keys_{license_type}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, 'w') as f:
            f.write(f"StarTrade License Keys\n")
            f.write(f"Generated: {datetime.utcnow().isoformat()}\n")
            f.write(f"Type: {license_type}\n")
            f.write(f"Duration: {duration_days} days\n")
            f.write(f"Price: ${price}\n")
            f.write(f"\n{'='*60}\n\n")
            for key in generated_keys:
                f.write(f"{key}\n")
        
        print(f"\n✅ Keys saved to file: {filename}")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        raise
    
    finally:
        client.close()
        print("\n✅ Database connection closed")


async def list_existing_keys(used: bool = None, limit: int = 20):
    """List existing license keys from database"""
    print("\n" + "="*60)
    print("EXISTING LICENSE KEYS")
    print("="*60)
    
    client = await init_database()
    
    try:
        query = {}
        if used is not None:
            query["is_used"] = used
        
        licenses = await License.find(query).limit(limit).to_list()
        
        if not licenses:
            print("No licenses found.")
            return
        
        print(f"\nFound {len(licenses)} license(s):\n")
        print(f"{'Key':<35} {'Type':<10} {'Days':<8} {'Used':<8} {'Created':<20}")
        print("-" * 90)
        
        for lic in licenses:
            created = lic.created_at.strftime("%Y-%m-%d %H:%M") if lic.created_at else "N/A"
            used_str = "✓" if lic.is_used else "✗"
            print(f"{lic.license_key:<35} {lic.license_type:<10} {lic.duration_days:<8} {used_str:<8} {created:<20}")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        raise
    
    finally:
        client.close()


def main():
    """Main function with argument parsing"""
    parser = argparse.ArgumentParser(
        description="StarTrade License Key Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate 1 PRO license (365 days)
  python generate_license_key.py --type PRO --duration 365
  
  # Generate 10 TRIAL licenses (30 days)
  python generate_license_key.py --type TRIAL --duration 30 --count 10
  
  # List existing unused keys
  python generate_license_key.py --list --unused
  
License Types:
  - TRIAL:   Trial version (typically 7-30 days)
  - BASIC:   Basic plan (1-3 months)
  - PRO:     Pro plan (6-12 months)
  - PREMIUM: Premium plan (12+ months)
        """
    )
    
    parser.add_argument('--type', type=str, default='PRO',
                        choices=['TRIAL', 'BASIC', 'PRO', 'PREMIUM'],
                        help='License type (default: PRO)')
    
    parser.add_argument('--duration', type=int, default=365,
                        help='License duration in days (default: 365)')
    
    parser.add_argument('--price', type=float, default=0.0,
                        help='License price (default: 0 for test keys)')
    
    parser.add_argument('--count', type=int, default=1,
                        help='Number of keys to generate (default: 1)')
    
    parser.add_argument('--list', action='store_true',
                        help='List existing license keys')
    
    parser.add_argument('--unused', action='store_true',
                        help='Show only unused keys (use with --list)')
    
    parser.add_argument('--limit', type=int, default=20,
                        help='Limit number of keys to show (default: 20)')
    
    args = parser.parse_args()
    
    # Validate
    if args.count < 1 or args.count > 100:
        print("ERROR: Count must be between 1 and 100")
        sys.exit(1)
    
    if args.duration < 1 or args.duration > 3650:
        print("ERROR: Duration must be between 1 and 3650 days")
        sys.exit(1)
    
    # Run
    try:
        if args.list:
            # List existing keys
            asyncio.run(list_existing_keys(
                used=False if args.unused else None,
                limit=args.limit
            ))
        else:
            # Generate new keys
            asyncio.run(generate_keys(
                license_type=args.type,
                duration_days=args.duration,
                price=args.price,
                count=args.count
            ))
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║        StarTrade License Key Generator v1.0             ║
    ║                  WebLabs © 2025                         ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    main()

