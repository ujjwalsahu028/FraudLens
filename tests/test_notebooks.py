import nbformat
import pytest
from nbclient import NotebookClient

from src.config import ROOT

books = sorted((ROOT / "notebooks").glob("*.ipynb"))
assert len(books) == 3


@pytest.mark.parametrize("path", books)
def test_notebook(path):
    book = nbformat.read(path, as_version=4)
    book.cells = [c for c in book.cells if c.source.strip()]
    assert len(book.cells) >= 5
    for cell in book.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
    NotebookClient(book, timeout=240, kernel_name="python3").execute(
        cwd=str(path.parent)
    )
    assert sum(bool(c.outputs) for c in book.cells if c.cell_type == "code") >= 2
    assert all(
        c.execution_count is not None for c in book.cells if c.cell_type == "code"
    )
