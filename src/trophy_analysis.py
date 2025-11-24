import urllib.request
import json
import ssl
from typing import List, Dict, Tuple
from src.logger import create_logger

logger = create_logger()

class TrophyAnalysis:
    def __init__(self):
        self.context = ssl.SSLContext(protocol=ssl.PROTOCOL_TLS_CLIENT)
        self.context.load_default_certs()
        self.base_url = "https://www.17lands.com"

    def _fetch_json(self, url: str) -> any:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            response = urllib.request.urlopen(req, context=self.context)
            return json.loads(response.read())
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None

    def fetch_trophy_list(self, set_code: str, event_type: str) -> List[Dict]:
        """Fetches the list of recent trophy decks for the given set and event."""
        url = f"{self.base_url}/data/trophies?expansion={set_code}&format={event_type}"
        return self._fetch_json(url)

    def fetch_deck_details(self, draft_id: str, deck_index: int) -> Dict:
        """Fetches the details (card list) for a specific deck."""
        url = f"{self.base_url}/data/deck?draft_id={draft_id}&deck_index={deck_index}"
        return self._fetch_json(url)

    def calculate_similarity(self, user_deck: List[str], trophy_deck: List[str]) -> float:
        """Calculates Jaccard similarity between two lists of card names."""
        if not user_deck or not trophy_deck:
            return 0.0
        
        set_user = set(user_deck)
        set_trophy = set(trophy_deck)
        
        intersection = len(set_user.intersection(set_trophy))
        union = len(set_user.union(set_trophy))
        
        return (intersection / union) * 100 if union > 0 else 0.0

    def find_similar_decks(self, user_deck: List[str], set_code: str, event_type: str, 
                           colors: str, limit: int = 5) -> List[Dict]:
        """
        Finds trophy decks similar to the user's deck.
        
        Args:
            user_deck: List of card names in the user's deck.
            set_code: The set code (e.g., "OTJ").
            event_type: The event type (e.g., "PremierDraft").
            colors: The color string of the user's deck (e.g., "UB").
            limit: Max number of decks to analyze/return.
            
        Returns:
            List of dictionaries containing trophy deck info and similarity score.
        """
        trophies = self.fetch_trophy_list(set_code, event_type)
        if not trophies:
            return []

        # Filter by color (exact match for now, could be loosened)
        # 17Lands colors are usually sorted string like "UB"
        sorted_colors = "".join(sorted(colors))
        candidates = [t for t in trophies if t.get('colors') == sorted_colors]
        
        # If not enough exact matches, try subset/superset or just take recent
        if len(candidates) < limit:
             candidates = trophies[:limit*2] # Fallback to recent if no color match
        else:
             candidates = candidates[:limit]

        results = []
        for cand in candidates:
            details = self.fetch_deck_details(cand['aggregate_id'], cand['deck_index'])
            if not details:
                continue
                
            # Extract card names from details
            # details['groups'] -> list of dicts. usually group[0] is maindeck
            trophy_cards = []
            if 'groups' in details:
                for group in details['groups']:
                    if group['name'] == 'Maindeck':
                        # group['cards'] is a list of IDs or dicts depending on endpoint?
                        # Based on test, it was list of IDs? Wait, previous test said:
                        # "First group: {'name': 'Maindeck', 'cards': [70502, ...]}" -> IDs
                        # But 'cards' key in root was dict of ID -> Data
                        # So we need to map IDs to Names using the 'cards' dict in details
                        
                        card_db = details.get('cards', {})
                        for card_id in group['cards']:
                            # card_id might be int, card_db keys might be str
                            c_data = card_db.get(str(card_id))
                            if c_data:
                                trophy_cards.append(c_data['name'])
                        break
            
            score = self.calculate_similarity(user_deck, trophy_cards)
            
            results.append({
                'similarity': score,
                'colors': cand['colors'],
                'rank': cand['end_rank'],
                'time': cand['time'],
                'link': f"https://www.17lands.com/deck/{cand['aggregate_id']}/{cand['deck_index']}",
                'cards': trophy_cards
            })
            
        # Sort by similarity
        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results
