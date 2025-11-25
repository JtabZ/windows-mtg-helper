from src import constants
from src.logger import create_logger

logger = create_logger()

class SignalMeter:
    def __init__(self, set_metrics):
        self.set_metrics = set_metrics

    def calculate_signals(self, pack_cards, current_pick):
        """
        Analyze the current pack to identify open colors (signals).
        Returns a dictionary mapping colors to a 'signal strength' score.
        """
        signal_scores = {color: 0.0 for color in constants.CARD_COLORS}
        
        # Only analyze if we are a few picks in, but not too late
        # Signals are most relevant in picks 3-8 of pack 1, and early pack 2/3
        # For simplicity, let's just analyze the current pack content regardless of pick for now,
        # but maybe weigh it by card count.
        
        if not pack_cards:
            return signal_scores

        # Group cards by color
        cards_by_color = {color: [] for color in constants.CARD_COLORS}
        
        for card in pack_cards:
            # Determine card color (use identity or mana cost)
            # For signals, we probably care about the card's effective color
            colors = card.get(constants.DATA_FIELD_COLORS, [])
            if not colors and constants.DATA_FIELD_MANA_COST in card:
                 # Simple parsing if colors not present (though they should be)
                 pass
            
            # Use the first color for simplicity if multicolor, or add to both?
            # Let's add to all colors in the card's identity
            for color in colors:
                if color in cards_by_color:
                    cards_by_color[color].append(card)

        # Calculate score for each color
        for color, cards in cards_by_color.items():
            if not cards:
                continue
            
            # Metric: Sum of GIHWR of top 3 cards in this color in this pack
            # Or average GIHWR of all cards in this color
            # Let's use GIHWR (Game in Hand Win Rate)
            
            gihwr_values = []
            for card in cards:
                # Access GIHWR from card data
                # Structure: card[DATA_FIELD_DECK_COLORS][color][DATA_FIELD_GIHWR]
                # We need to be careful about which deck color stats we use. 
                # Usually 'All Decks' is a safe bet or the specific color deck.
                # Let's use 'All Decks' for general card quality.
                
                try:
                    deck_stats = card.get(constants.DATA_FIELD_DECK_COLORS, {}).get(constants.FILTER_OPTION_ALL_DECKS, {})
                    gihwr = deck_stats.get(constants.DATA_FIELD_GIHWR, 0.0)
                    if gihwr > 0:
                        gihwr_values.append(gihwr)
                except Exception:
                    continue
            
            if not gihwr_values:
                continue
                
            # Sort descending
            gihwr_values.sort(reverse=True)
            
            # Take top 2 cards (representing the "signal" cards)
            top_cards = gihwr_values[:2]
            
            if top_cards:
                # Average of top cards
                avg_score = sum(top_cards) / len(top_cards)
                signal_scores[color] = avg_score

        return signal_scores
