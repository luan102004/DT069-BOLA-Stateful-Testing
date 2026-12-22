# conftest.py cho pytest — thêm src vào PYTHONPATH
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
