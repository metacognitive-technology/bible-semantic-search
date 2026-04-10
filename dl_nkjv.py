import urllib.request
import os

url = "https://raw.githubusercontent.com/anada10/bible-nkjv-embedding/main/NKJV_bible.json"

print("Downloading NKJV Bible...")
try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    response = urllib.request.urlopen(req)
    data = response.read()
    
    with open('nkjv.json', 'wb') as f:
        f.write(data)
        
    print("Successfully saved to nkjv.json")
except Exception as e:
    print(f"Error downloading NKJV: {e}")
