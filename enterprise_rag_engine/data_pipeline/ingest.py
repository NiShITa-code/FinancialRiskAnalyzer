import os
import requests
import time
from bs4 import BeautifulSoup
import pandas as pd

# We will use the SEC's official EDGAR API directly to avoid needing a paid sec-api key
def get_sec_data(ticker, form_type="10-K"):
    headers = {
        # SEC requires a descriptive User-Agent
        "User-Agent": "Parth (parth.developer@gmail.com)" 
    }
    
    print(f"Fetching CIK for {ticker}...")
    # Get CIK
    tickers_url = "https://www.sec.gov/files/company_tickers.json"
    response = requests.get(tickers_url, headers=headers)
    
    if response.status_code != 200:
        print("Failed to fetch CIK list.")
        return None
        
    tickers_data = response.json()
    cik = None
    for entry in tickers_data.values():
        if entry["ticker"] == ticker.upper():
            cik = str(entry["cik_str"]).zfill(10)
            break
            
    if not cik:
        print(f"CIK not found for {ticker}")
        return None
        
    print(f"Found CIK: {cik}. Fetching submissions...")
    
    # Get submissions
    submissions_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    response = requests.get(submissions_url, headers=headers)
    
    if response.status_code != 200:
        print(f"Failed to fetch submissions for CIK {cik}")
        return None
        
    data = response.json()
    filings = data["filings"]["recent"]
    
    # Find the latest 10-K
    for col_idx, f_type in enumerate(filings["form"]):
        if f_type == form_type:
            accession_number = filings["accessionNumber"][col_idx].replace("-", "")
            primary_doc = filings["primaryDocument"][col_idx]
            
            doc_url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession_number}/{primary_doc}"
            print(f"Found {form_type} document URL: {doc_url}")
            
            print("Downloading document...")
            doc_response = requests.get(doc_url, headers=headers)
            
            if doc_response.status_code == 200:
                print("Download successful.")
                html_content = doc_response.text
                
                os.makedirs("raw_data", exist_ok=True)
                file_path = f"raw_data/{ticker}_10K_raw.html"
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(html_content)
                print(f"Saved raw SEC filing to {file_path}")
                return file_path
            else:
                print("Failed to download document.")
                return None
                
    print(f"No {form_type} found for {ticker}")
    return None

if __name__ == "__main__":
    # We will process a portfolio of top tech companies to build a robust database
    tickers = ["AAPL", "MSFT", "TSLA", "NVDA"]
    
    for ticker in tickers:
        print(f"\n--- Processing {ticker} ---")
        file_path = get_sec_data(ticker)
        
        # Respect SEC API rate limits (max 10 requests per second, we'll be safe)
        time.sleep(1)
