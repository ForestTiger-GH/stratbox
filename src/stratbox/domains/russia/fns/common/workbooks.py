"""fns / common / workbooks."""



class CellSheet:
    def __init__(self, sheet):
        self.name, self.nrows, self.ncols = sheet.name, sheet.rows, sheet.columns
        self._cells = {(cell.row - 1, cell.column - 1): cell for cell in sheet.cells}

    def cell_value(self, row, column):
        cell = self._cells.get((row, column))
        return "" if cell is None or cell.value is None else cell.value

    def cell(self, row, column):
        return self._cells.get((row, column))


class CellBook:
    def __init__(self, workbook):
        self._sheets = {sheet.name: sheet for sheet in workbook.sheets}
        self.inventory = getattr(workbook, 'sheet_inventory', tuple(self._sheets))
        self._index = {}

    def sheet_names(self):
        return tuple(self._sheets)

    def sheet_by_name(self, name):
        if name not in self._index:
            self._index[name] = CellSheet(self._sheets[name])
        return self._index[name]
