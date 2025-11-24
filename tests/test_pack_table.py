import pytest
from unittest.mock import MagicMock, patch
from src.ui.pack_table import PackTable

def test_pack_table_init():
    app = MagicMock()
    frame = MagicMock()
    app.fonts_dict = {"All.TableRow": "font"}
    app.table_width = 100
    
    # Mock _create_header to return a mock tree
    mock_tree = MagicMock()
    app._create_header.return_value = mock_tree
    
    pack_table = PackTable(app, frame)
    
    assert pack_table.app == app
    assert pack_table.frame == frame
    assert pack_table.tree == mock_tree
    app._create_header.assert_called_once()

def test_pack_table_update():
    app = MagicMock()
    frame = MagicMock()
    app.fonts_dict = {"All.TableRow": "font"}
    app.table_width = 100
    mock_tree = MagicMock()
    mock_tree.get_children.return_value = []
    app._create_header.return_value = mock_tree
    
    pack_table = PackTable(app, frame)
    
    # Mock dependencies for update
    app.set_metrics = MagicMock()
    app.tier_data = MagicMock()
    app.configuration = MagicMock()
    app.draft.current_pick = 1
    app.table_info = {"pack_table": MagicMock(column="Column1", reverse=False)}
    app._identify_card_row_tag.return_value = "tag"
    
    # Mock CardResult
    with patch('src.ui.pack_table.CardResult') as MockCardResult:
        mock_result_instance = MockCardResult.return_value
        mock_result_instance.return_results.return_value = [
            {"results": ["Card1", "1", "W", "1.0", "50.0", "50.0", "50.0"]}
        ]
        
        fields = {"Column1": "Name"}
        pack_table.update([], {}, fields)
        
        # Verify tree interactions
        mock_tree.delete.assert_not_called() # get_children returns empty
        mock_tree.config.assert_called_with(height=1)
        mock_tree.insert.assert_called()
