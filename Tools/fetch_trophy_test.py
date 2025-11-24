import urllib.request
import json
import ssl

context = ssl.SSLContext(protocol=ssl.PROTOCOL_TLS_CLIENT)
context.load_default_certs()

def fetch_json(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        response = urllib.request.urlopen(req, context=context)
        return json.loads(response.read())
    except Exception as e:
        print(f"Error: {e}")
        return None

url_list = "https://www.17lands.com/data/trophies?expansion=OTJ&format=PremierDraft"
trophies = fetch_json(url_list)

if trophies:
    first = trophies[0]
    draft_id = first.get('aggregate_id')
    deck_index = first.get('deck_index')
    
    url_deck = f"https://www.17lands.com/data/deck?draft_id={draft_id}&deck_index={deck_index}"
    deck = fetch_json(url_deck)
    
    if deck:
        groups = deck.get('groups')
        print(f"Groups type: {type(groups)}")
        if isinstance(groups, list):
             print("First group:", groups[0])
