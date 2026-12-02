"""minfin / common / cells."""



def _scalar(cell):
    return cell.value if cell is not None else None


def _text(cell):
    value = _scalar(cell)
    return " ".join(str(value if value is not None else "").split())
