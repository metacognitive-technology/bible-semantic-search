import urllib.request
import json
import time

repo_url = "https://api.github.com/repos/aruljohn/Bible-niv/contents"
req = urllib.request.Request(repo_url)
# Add basic headers to avoid instant rate limits
req.add_header('User-Agent', 'Mozilla/5.0')
try:
    response = urllib.request.urlopen(req)
    contents = json.loads(response.read())
except Exception as e:
    print(f"Error fetching repo contents: {e}")
    exit(1)

niv_books = []
for item in contents:
    if item['name'].endswith('.json') and item['name'] != "Books.json":
        dl_url = item['download_url']
        try:
            req_dl = urllib.request.Request(dl_url)
            req_dl.add_header('User-Agent', 'Mozilla/5.0')
            book_data = json.loads(urllib.request.urlopen(req_dl).read())
            niv_books.append(book_data)
            print(f"Downloaded {item['name']}")
        except Exception as e:
            print(f"Failed to DL {item['name']}: {e}")
        time.sleep(0.5)

with open('niv_raw.json', 'w') as f:
    json.dump(niv_books, f)
    
print("Saved niv_raw.json")
