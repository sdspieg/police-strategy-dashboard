#!/usr/bin/env python3
"""
Generate sample data for testing the police dashboard application.
This creates a mock 'scraped_Google Search_metadata' directory with sample JSONL files.
"""

import os
import json
import random
from datetime import datetime, timedelta

# Sample police department names
DEPARTMENTS = [
    "New York Police Department",
    "Los Angeles Police Department", 
    "Chicago Police Department",
    "Houston Police Department",
    "Philadelphia Police Department",
    "Phoenix Police Department",
    "San Antonio Police Department",
    "San Diego Police Department",
    "Dallas Police Department",
    "San Jose Police Department",
    "Austin Police Department",
    "Jacksonville Sheriff's Office",
    "Fort Worth Police Department",
    "Columbus Division of Police",
    "San Francisco Police Department"
]

def generate_attachment():
    """Generate a random attachment object."""
    strategies = ["community policing strategy", "crime reduction strategy", 
                  "strategic plan", "tactical strategy", "prevention strategy"]
    return {
        "title": f"{random.choice(strategies)} {random.randint(2020, 2024)}",
        "url": f"https://example.com/docs/strategy_{random.randint(1000, 9999)}.pdf",
        "type": "PDF",
        "size": f"{random.randint(100, 5000)}KB"
    }

def generate_search_result():
    """Generate a random search result entry."""
    result = {
        "title": f"Police Strategy Document {random.randint(1, 100)}",
        "snippet": "This document outlines our strategic approach to community policing...",
        "url": f"https://example.com/page/{random.randint(1000, 9999)}",
        "date": (datetime.now() - timedelta(days=random.randint(1, 365))).isoformat(),
        "attachments": []
    }
    
    # Randomly add 0-3 attachments
    num_attachments = random.choices([0, 1, 2, 3], weights=[40, 30, 20, 10])[0]
    for _ in range(num_attachments):
        result["attachments"].append(generate_attachment())
    
    return result

def main():
    # Create the sample data directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(base_dir)
    data_dir = os.path.join(parent_dir, "scraped_Google Search_metadata")
    
    os.makedirs(data_dir, exist_ok=True)
    print(f"Creating sample data in: {data_dir}")
    
    # Generate JSONL files for each department
    for dept in DEPARTMENTS:
        # Convert department name to filename format
        filename = dept.replace(" ", "_").replace("'", "") + ".jsonl"
        filepath = os.path.join(data_dir, filename)
        
        # Generate 20-100 search results per department
        num_results = random.randint(20, 100)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            for _ in range(num_results):
                result = generate_search_result()
                f.write(json.dumps(result) + '\n')
        
        print(f"Created {filename} with {num_results} results")
    
    print(f"\n✅ Sample data generation complete!")
    print(f"Generated {len(DEPARTMENTS)} files in {data_dir}")

if __name__ == "__main__":
    main()