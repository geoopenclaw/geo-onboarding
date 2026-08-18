#!/usr/bin/env python3
"""
Add phone number to WhatsApp allowlist
"""

import json
import subprocess
import sys

def add_to_allowlist(phone_number):
    """Add phone number to WhatsApp allowlist"""
    
    config_path = "/Users/geowmai/.openclaw/openclaw.json"
    
    # Read current config
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    # Check if number already exists
    allowlist = config.get('channels', {}).get('whatsapp', {}).get('allowFrom', [])
    group_allowlist = config.get('channels', {}).get('whatsapp', {}).get('groupAllowFrom', [])
    
    if phone_number in allowlist:
        print(f"Number {phone_number} already in allowlist")
        return False
    
    # Add to allowlists
    config['channels']['whatsapp']['allowFrom'] = allowlist + [phone_number]
    config['channels']['whatsapp']['groupAllowFrom'] = group_allowlist + [phone_number]
    
    # Write back
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"Added {phone_number} to allowlist")
    return True

if __name__ == '__main__':
    if len(sys.argv) > 1:
        phone = sys.argv[1]
        add_to_allowlist(phone)
    else:
        print("Usage: python3 add_allowlist.py <phone_number>")
