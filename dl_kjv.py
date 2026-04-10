import urllib.request
import os

url = "https://raw.githubusercontent.com/thiagobodruk/bible/master/json/en_kjv.json"

print("Downloading KJV Bible...")
try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    response = urllib.request.urlopen(req)
    data = response.read()
    
    with open('kjv.json', 'wb') as f:
        f.write(data)
        
    print("Successfully saved to kjv.json")
except Exception as e:
    print(f"Error downloading KJV: {e}")
