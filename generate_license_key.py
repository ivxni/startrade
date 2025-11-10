"""
License Key Generator for StarTrade

This script generates license keys and saves them to the MongoDB database.
Can be used for testing or creating keys for customers.

Usage:
    python generate_license_key.py --type basic --duration 30 --count 1
    python generate_license_key.py --list
"""

import secrets
import string
import asyncio
from datetime import datetime, timedelta
import argparse
import sys
import os
from pathlib import Path

try:
    from motor.motor_asyncio import AsyncIOMotorClient
    from dotenv import load_dotenv
except ImportError as e:
    print(f"ERROR: Missing required packages: {e}")
    print("\nPlease install:")
    print("  pip install motor python-dotenv")
    sys.exit(1)


# Load environment variables
env_path = Path(__file__).parent / "backend" / ".env"
load_dotenv(env_path)

# Get MongoDB settings
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "startrade")


def generate_license_key(license_tier: str) -> str:
    """Generate a unique license key in format: STARTRADE-TIER-RANDOMCODE"""
    # Map tier to code
    tier_codes = {
        'starter': 'STAR',
        'monthly': 'MNTH',
        'yearly': 'YEAR'
    }
    type_code = tier_codes.get(license_tier.lower(), license_tier.upper()[:4])
    random_code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))
    return f"STARTRADE-{type_code}-{random_code}"


async def generate_keys(license_tier: str, duration_days: int, price: float, count: int):
    """
    Generate license keys and save to database
    
    Args:
        license_tier: Tier of license (STARTER, MONTHLY, YEARLY)
        duration_days: How many days the license is valid
        price: Price of the license (0 for free/test keys)
        count: Number of keys to generate
    """
    print("\n" + "="*60)
    print("GENERATING LICENSE KEYS")
    print("="*60)
    print(f"Tier: {license_tier}")
    print(f"Duration: {duration_days} days")
    print(f"Price: ${price}")
    print(f"Count: {count}")
    print("="*60 + "\n")
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[MONGODB_DB_NAME]
    licenses_collection = db.licenses
    
    print(f"[OK] Connected to MongoDB: {MONGODB_DB_NAME}\n")
    
    generated_keys = []
    
    try:
        for i in range(count):
            key = generate_license_key(license_tier)
            created_at = datetime.utcnow()
            
            # Create license document
            license_doc = {
                "license_key": key,
                "license_tier": license_tier.lower(),
                "license_type": license_tier.lower(),  # Legacy compatibility
                "duration_days": duration_days,
                "price": price,
                "is_used": False,
                "used_by_user_id": None,
                "created_at": created_at,
            }
            
            # Save to database
            await licenses_collection.insert_one(license_doc)
            
            generated_keys.append({
                "key": key,
                "tier": license_tier
            })
            print(f"[{i+1}/{count}] Generated: {key}")
        
        print("\n" + "="*60)
        print("[SUCCESS] ALL KEYS GENERATED SUCCESSFULLY!")
        print("="*60)
        print("\nGenerated Keys:")
        print("-" * 60)
        for item in generated_keys:
            print(f"  {item['key']} ({item['tier']})")
        print("-" * 60)
        
        # Save to file
        filename = f"license_keys_{license_tier}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, 'w') as f:
            f.write(f"StarTrade License Keys\n")
            f.write(f"Generated: {datetime.utcnow().isoformat()}\n")
            f.write(f"Tier: {license_tier}\n")
            f.write(f"Duration: {duration_days} days\n")
            f.write(f"Price: ${price}\n")
            f.write(f"\n{'='*60}\n\n")
            for item in generated_keys:
                f.write(f"{item['key']}\n")
        
        print(f"\n[OK] Keys saved to file: {filename}")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        raise
    
    finally:
        client.close()
        print("\n[OK] Database connection closed")


async def list_existing_keys(used: bool = None, limit: int = 20):
    """List existing license keys from database"""
    print("\n" + "="*60)
    print("EXISTING LICENSE KEYS")
    print("="*60)
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[MONGODB_DB_NAME]
    licenses_collection = db.licenses
    
    print(f"[OK] Connected to MongoDB: {MONGODB_DB_NAME}\n")
    
    try:
        query = {}
        if used is not None:
            query["is_used"] = used
        
        cursor = licenses_collection.find(query).limit(limit)
        licenses = await cursor.to_list(length=limit)
        
        if not licenses:
            print("No licenses found.")
            return
        
        print(f"Found {len(licenses)} license(s):\n")
        print(f"{'Key':<40} {'Tier':<10} {'Days':<8} {'Used':<8} {'Created':<20}")
        print("-" * 100)
        
        for lic in licenses:
            key = lic.get('license_key', 'N/A')
            license_tier = lic.get('license_tier', lic.get('license_type', 'N/A'))  # Fallback to license_type
            duration_days = lic.get('duration_days', 0)
            is_used = lic.get('is_used', False)
            created_at = lic.get('created_at')
            
            created = created_at.strftime("%Y-%m-%d %H:%M") if created_at else "N/A"
            used_str = "YES" if is_used else "NO"
            
            print(f"{key:<40} {license_tier:<10} {duration_days:<8} {used_str:<8} {created:<20}")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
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
  # Generate 1 MONTHLY license (30 days)
  python generate_license_key.py --tier MONTHLY --duration 30
  
  # Generate 10 STARTER licenses (7 days)
  python generate_license_key.py --tier STARTER --duration 7 --count 10
  
  # List existing unused keys
  python generate_license_key.py --list --unused
  
License Tiers:
  - STARTER: Starter plan (7 days, 3 pairs, can only be purchased once)
  - MONTHLY: Monthly plan (30 days, all 7 pairs, can be renewed)
  - YEARLY:  Yearly plan (365 days, all 7 pairs, can be renewed)
        """
    )
    
    parser.add_argument('--tier', '--type', type=str, default='MONTHLY',
                        choices=['STARTER', 'MONTHLY', 'YEARLY'],
                        help='License tier (default: MONTHLY)')
    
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
                license_tier=args.tier,
                duration_days=args.duration,
                price=args.price,
                count=args.count
            ))
    except KeyboardInterrupt:
        print("\n\n[WARNING] Operation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    print("\n" + "="*60)
    print("StarTrade License Key Generator v1.0")
    print("WebLabs (c) 2025")
    print("="*60 + "\n")
    
    main()
