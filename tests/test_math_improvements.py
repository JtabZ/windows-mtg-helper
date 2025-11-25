import unittest
from src.card_logic import CardResult, deck_rating
from src import constants
from dataclasses import dataclass

@dataclass
class MockDeckType:
    recommended_creature_count: int
    cmc_average: float
    distribution: list

class TestMathImprovements(unittest.TestCase):

    def test_bayesian_average(self):
        # Mock dependencies for CardResult
        cr = CardResult(None, None, None, 1)
        
        # Test Case 1: 0 games played. Should return prior mean.
        # win_rate=0, games=0, prior_mean=55.0, confidence=100
        # Formula: (0 + 100*0.55) / (0 + 100) = 55 / 100 = 0.55 -> 55.0
        result = cr.calculate_bayesian_average(0, 0, 55.0, 100)
        self.assertAlmostEqual(result, 55.0)

        # Test Case 2: High games played. Should be close to observed win rate.
        # win_rate=60.0, games=10000, prior_mean=50.0, confidence=100
        # Wins = 6000. 
        # (6000 + 100*0.5) / (10000 + 100) = 6050 / 10100 = 0.599... -> ~59.9
        result = cr.calculate_bayesian_average(60.0, 10000, 50.0, 100)
        self.assertAlmostEqual(result, 59.9, places=1)

        # Test Case 3: Equal weight.
        # win_rate=100.0, games=100, prior_mean=0.0, confidence=100
        # Wins = 100.
        # (100 + 0) / (100 + 100) = 0.5 -> 50.0
        result = cr.calculate_bayesian_average(100.0, 100, 0.0, 100)
        self.assertAlmostEqual(result, 50.0)

    def test_deck_rating_cmc_penalty(self):
        # Setup mock deck and deck type
        # We need a deck that triggers the CMC penalty but passes other checks
        # recommended_creature_count = 1
        # cmc_average = 2.0
        
        deck_type = MockDeckType(
            recommended_creature_count=1,
            cmc_average=2.0,
            distribution=[0]*7
        )
        
        # Create a deck with 1 creature of CMC 4
        # This gives average CMC of 4.0, which is 2.0 higher than limit (2.0)
        # Old penalty: -50
        # New penalty: (4.0 - 2.0) * 50 = 100
        
        card = {
            constants.DATA_FIELD_DECK_COLORS: {
                "W": {constants.DATA_FIELD_GIHWR: 60.0}
            },
            constants.DATA_FIELD_CMC: 4.0,
            constants.DATA_FIELD_TYPES: [constants.CARD_TYPE_CREATURE],
            constants.DATA_FIELD_MANA_COST: "{3}{W}",
            constants.DATA_FIELD_COLORS: ["W"],
            constants.DATA_FIELD_NAME: "Mock Creature"
        }
        deck = [card]
        
        # Threshold 50.0, so GIHWR 60 adds 10 points to rating initially.
        # Rating = 10 (GIHWR) - 0 (creature count) - 100 (CMC penalty) = -90
        
        rating = deck_rating(deck, deck_type, "W", 50.0)
        
        # We expect a significantly negative rating due to high CMC penalty
        # Exact calculation:
        # Rating start: 60 (GIHWR)
        # Creature count: 1 >= 1, penalty 0
        # CMC: 4.0 > 2.0. Diff = 2.0. Penalty = 2.0 * 50 = 100.
        # Final: 60 - 100 = -40
        
        self.assertEqual(rating, -40)

        # Test with smaller deviation
        # CMC 2.5. Diff 0.5. Penalty 25.
        card[constants.DATA_FIELD_CMC] = 2.5
        # Rating: 60 - 25 = 35
        rating = deck_rating(deck, deck_type, "W", 50.0)
        self.assertEqual(rating, 35)

if __name__ == '__main__':
    unittest.main()
