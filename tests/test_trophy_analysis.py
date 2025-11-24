import pytest
from unittest.mock import MagicMock, patch
from src.trophy_analysis import TrophyAnalysis

def test_trophy_analysis_init():
    """Test TrophyAnalysis initialization"""
    analyzer = TrophyAnalysis()
    assert analyzer.base_url == "https://www.17lands.com"

def test_calculate_similarity_empty():
    """Test similarity calculation with empty decks"""
    analyzer = TrophyAnalysis()
    assert analyzer.calculate_similarity([], []) == 0.0
    assert analyzer.calculate_similarity(["Card1"], []) == 0.0

def test_calculate_similarity_identical():
    """Test similarity calculation with identical decks"""
    analyzer = TrophyAnalysis()
    deck = ["Card1", "Card2", "Card3"]
    assert analyzer.calculate_similarity(deck, deck) == 100.0

def test_calculate_similarity_partial():
    """Test similarity calculation with partial overlap"""
    analyzer = TrophyAnalysis()
    deck1 = ["Card1", "Card2", "Card3"]
    deck2 = ["Card2", "Card3", "Card4"]
    # Intersection: 2 (Card2, Card3)
    # Union: 4 (Card1, Card2, Card3, Card4)
    # Similarity: 2/4 * 100 = 50.0
    assert analyzer.calculate_similarity(deck1, deck2) == 50.0

@patch('src.trophy_analysis.TrophyAnalysis._fetch_json')
def test_fetch_trophy_list(mock_fetch):
    """Test fetching trophy list"""
    mock_fetch.return_value = [
        {'colors': 'UB', 'aggregate_id': 'test123', 'deck_index': 0}
    ]
    
    analyzer = TrophyAnalysis()
    result = analyzer.fetch_trophy_list("OTJ", "PremierDraft")
    
    assert result is not None
    assert len(result) == 1
    assert result[0]['colors'] == 'UB'

@patch('src.trophy_analysis.TrophyAnalysis._fetch_json')
def test_fetch_deck_details(mock_fetch):
    """Test fetching deck details"""
    mock_fetch.return_value = {
        'groups': [{'name': 'Maindeck', 'cards': [1, 2, 3]}],
        'cards': {
            '1': {'name': 'Card1'},
            '2': {'name': 'Card2'},
            '3': {'name': 'Card3'}
        }
    }
    
    analyzer = TrophyAnalysis()
    result = analyzer.fetch_deck_details("test123", 0)
    
    assert result is not None
    assert 'groups' in result
    assert 'cards' in result
