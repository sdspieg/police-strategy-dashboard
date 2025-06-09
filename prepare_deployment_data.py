#!/usr/bin/env python3
"""
Prepare data for deployment by creating a lightweight summary file
This avoids deploying large JSONL files to Heroku
"""

import os
import json
import pandas as pd
from tqdm import tqdm

def clean_agency_name(filename):
    """Remove query terms and clean up agency name"""
    name = filename.replace('.jsonl', '')
    
    # Remove common query patterns
    patterns = [
        '_strategy_OR_strategic',
        '_strategi.*_OR_strategi.*',
        '_estrat.*_OR_estrat.*',
        '_stratégie_OR_stratégique',
        '_Strategie_OR_strategisch',
        '_strategia_OR_strategico',
        '_אסטרטגיה_OR_אסטרטגי',
        '_전략_OR_전략적',
        '_策略_OR_策略性',
        '_strateji_OR_stratejik'
    ]
    
    import re
    for pattern in patterns:
        name = re.sub(pattern, '', name)
    
    # Replace underscores with dots for domains
    parts = name.split('_')
    if len(parts) > 2 and parts[0] in ['www', 'https']:
        name = '.'.join(parts)
    else:
        name = name.replace('_', ' ')
    
    return name

def extract_country(filename):
    """Extract country from filename based on domain patterns"""
    filename_lower = filename.lower()
    
    # Country mappings
    if '_police_uk_' in filename:
        return 'United Kingdom'
    elif 'poliisi_fi' in filename:
        return 'Finland'
    elif 'politi_dk' in filename:
        return 'Denmark'
    elif '.ca_' in filename or 'gc_ca' in filename:
        return 'Canada'
    elif '_gov_au' in filename or '.au_' in filename:
        return 'Australia'
    elif '_gob_ar' in filename or '.ar_' in filename:
        return 'Argentina'
    elif '.de_' in filename or '_de_' in filename:
        return 'Germany'
    elif '.cl_' in filename or '_cl_' in filename:
        return 'Chile'
    elif '.cn_' in filename or '_cn_' in filename:
        return 'China'
    elif '_gob_mx' in filename or '.mx_' in filename:
        return 'Mexico'
    elif '.ke_' in filename or '_ke_' in filename:
        return 'Kenya'
    elif '.jp_' in filename or '_jp_' in filename:
        return 'Japan'
    elif '.ng_' in filename or '_ng_' in filename:
        return 'Nigeria'
    elif '.br_' in filename or '_br_' in filename:
        return 'Brazil'
    elif 'gouv_fr' in filename or '.fr_' in filename:
        return 'France'
    elif '.kr_' in filename or '_kr_' in filename:
        return 'South Korea'
    elif '.hk_' in filename or '_hk_' in filename:
        return 'Hong Kong'
    elif '.il_' in filename or '_il_' in filename:
        return 'Israel'
    elif '.sg_' in filename or '_sg_' in filename:
        return 'Singapore'
    elif '.co_' in filename or '_co_' in filename:
        return 'Colombia'
    elif '.be_' in filename or '_be_' in filename:
        return 'Belgium'
    elif '.nl_' in filename or '_nl_' in filename:
        return 'Netherlands'
    elif '.it_' in filename or '_it_' in filename:
        return 'Italy'
    elif '.za_' in filename or '_za_' in filename:
        return 'South Africa'
    elif '_gov' in filename or '.gov' in filename:
        return 'United States'
    else:
        return 'Other'

def process_data_directory(data_dir):
    """Process all JSONL files and create summary"""
    print(f"Processing data from: {data_dir}")
    
    summary_data = []
    
    # Get all JSONL files
    jsonl_files = [f for f in os.listdir(data_dir) if f.endswith('.jsonl')]
    
    for filename in tqdm(jsonl_files, desc="Processing files"):
        file_path = os.path.join(data_dir, filename)
        
        # Count rows and attachments
        row_count = 0
        attachment_count = 0
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    row_count += 1
                    try:
                        data = json.loads(line)
                        attachment_count += len(data.get('attachments', []))
                    except json.JSONDecodeError:
                        continue
            
            summary_data.append({
                'filename': filename,
                'source': clean_agency_name(filename),
                'country': extract_country(filename),
                'rows': row_count,
                'attachments': attachment_count
            })
        except Exception as e:
            print(f"Error processing {filename}: {e}")
    
    return pd.DataFrame(summary_data)

def main():
    # Define data directories
    base_dir = os.path.dirname(os.path.abspath(__file__))
    main_data_dir = '/mnt/g/My Drive/HCSS Projects - trash/HCSS Projects/TNO/Police/Benchmark/scraped_Google Search_metadata'
    
    # Process main data directory
    if os.path.exists(main_data_dir):
        print("Processing main international police data...")
        df = process_data_directory(main_data_dir)
        
        # Save summary
        output_file = os.path.join(base_dir, 'police_data_summary.json')
        df.to_json(output_file, orient='records', indent=2)
        
        print(f"\nSummary created: {output_file}")
        print(f"Total agencies: {len(df)}")
        print(f"Total countries: {df['country'].nunique()}")
        print(f"Total search results: {df['rows'].sum():,}")
        print(f"Total attachments: {df['attachments'].sum():,}")
        print(f"File size: {os.path.getsize(output_file) / 1024:.1f} KB")
    else:
        print(f"Data directory not found: {main_data_dir}")

if __name__ == "__main__":
    main()