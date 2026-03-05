import os
import re
from bs4 import BeautifulSoup

def clean_sec_html(file_path):
    print(f"Reading raw file: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return None

    print("Parsing HTML with BeautifulSoup...")
    soup = BeautifulSoup(html_content, 'lxml')
    
    # 1. Remove massive unreadable sections (tables, style tags, scripts, images)
    print("Stripping CSS, scripts, and tables...")
    for tag in soup(['style', 'script', 'table', 'img', 'svg']):
        tag.decompose()
        
    # 2. Extract text and clean up whitespace
    text = soup.get_text(separator='\n')
    
    # 3. Aggressive text cleaning using Regex
    print("Normalizing text layout...")
    # Remove multiple blank lines
    text = re.sub(r'\n\s*\n', '\n\n', text)
    # Remove excessive spaces
    text = re.sub(r' +', ' ', text)
    # Remove lines that are just numbers (usually page numbers or table remnants)
    text = re.sub(r'^\s*[\d,\.]+\s*$\n', '', text, flags=re.MULTILINE)
    
    # 4. Optional: Isolate specific sections (like Item 1A: Risk Factors)
    # This is a basic implementation; SEC formatting varies wildly between companies
    
    clean_path = file_path.replace('_raw.html', '_clean.txt')
    with open(clean_path, 'w', encoding='utf-8') as f:
        f.write(text.strip())
        
    print(f"Clean text saved to {clean_path}")
    return text

import glob

if __name__ == "__main__":
    raw_files = glob.glob("raw_data/*_raw.html")
    if not raw_files:
        print("No raw data found. Please run ingest.py first.")
    else:
        for raw_file in raw_files:
            clean_sec_html(raw_file)
