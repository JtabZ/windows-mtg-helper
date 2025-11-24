import math
from src import constants

def fixed_map(style, option):
    ''' Returns the style map for 'option' with any styles starting with
     ("!disabled", "!selected", ...) filtered out
     style.map() returns an empty list for missing options, so this should
     be future-safe'''
    return [elm for elm in style.map("Treeview", query_opt=option)
            if elm[:2] != ("!disabled", "!selected")]


def control_table_column(table, column_fields, table_width=None):
    """Hide disabled table columns"""
    visible_columns = {}
    last_field_index = 0
    for count, (key, value) in enumerate(column_fields.items()):
        if value != constants.DATA_FIELD_DISABLED:
            table.heading(key, text=value.upper())
            # visible_columns.append(key)
            visible_columns[key] = count
            last_field_index = count

    table["displaycolumns"] = list(visible_columns.keys())

    # Resize columns if there are fewer than 4
    if table_width:
        total_visible_columns = len(visible_columns)
        width = table_width
        offset = 0
        if total_visible_columns <= 4:
            proportions = constants.TABLE_PROPORTIONS[total_visible_columns - 1]
            for column in table["displaycolumns"]:
                column_width = min(int(math.ceil(
                    proportions[offset] * table_width)), width)
                width -= column_width
                offset += 1
                table.column(column, width=column_width)

            table["show"] = "headings"  # use after setting columns

    return last_field_index, visible_columns
