import tkinter
from src import constants
from src.card_logic import CardResult, field_process_sort
from src.logger import create_logger
from src.ui.utils import control_table_column

logger = create_logger()

class PackTable:
    def __init__(self, app, frame):
        self.app = app
        self.frame = frame
        self.tree = self._create_tree()

    def _create_tree(self):
        headers = {"Column1": {"width": .46, "anchor": tkinter.W},
                   "Column2": {"width": .18, "anchor": tkinter.CENTER},
                   "Column3": {"width": .18, "anchor": tkinter.CENTER},
                   "Column4": {"width": .18, "anchor": tkinter.CENTER},
                   "Column5": {"width": .18, "anchor": tkinter.CENTER},
                   "Column6": {"width": .18, "anchor": tkinter.CENTER},
                   "Column7": {"width": .18, "anchor": tkinter.CENTER}}
        
        return self.app._create_header("pack_table", self.frame, 0, self.app.fonts_dict["All.TableRow"], headers,
                                      self.app.table_width, True, True, constants.TABLE_STYLE, False)

    def pack(self, **kwargs):
        self.tree.pack(**kwargs)

    def winfo_width(self):
        return self.tree.winfo_width()

    def update(self, card_list, filtered_colors, fields):
        '''Update the table that lists the cards within the current pack'''
        try:
            result_class = CardResult(
                self.app.set_metrics, self.app.tier_data, self.app.configuration, self.app.draft.current_pick)
            result_list = result_class.return_results(
                card_list, filtered_colors, fields.values())

            # clear the previous rows
            for row in self.tree.get_children():
                self.tree.delete(row)

            list_length = len(result_list)

            if list_length:
                self.tree.config(height=list_length)
            else:
                self.tree.config(height=0)

            # Update the filtered column header with the filtered colors
            last_field_index, visible_columns = control_table_column(
                self.tree, fields, self.app.table_width)

            if self.app.table_info["pack_table"].column in visible_columns:
                column_index = visible_columns[self.app.table_info["pack_table"].column]
                direction = self.app.table_info["pack_table"].reverse
                result_list = sorted(result_list, key=lambda d: field_process_sort(
                    d["results"][column_index]), reverse=direction)
            else:
                result_list = sorted(result_list, key=lambda d: field_process_sort(
                    d["results"][last_field_index]), reverse=True)

            for count, card in enumerate(result_list):
                row_tag = self.app._identify_card_row_tag(
                    self.app.configuration.settings,
                    card,
                    count)
                field_values = tuple(card["results"])
                self.tree.insert(
                    "", index=count, iid=count, values=field_values, tag=(row_tag,))
            
            # Accessing private method via name mangling
            self.tree.bind("<<TreeviewSelect>>", lambda event: self.app._Overlay__process_table_click(
                event, table=self.tree, card_list=card_list, selected_color=filtered_colors, fields=fields))
        except Exception as error:
            logger.error(error)
