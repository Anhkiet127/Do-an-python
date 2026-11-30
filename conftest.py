"""conftest.py goc: them thu muc src vao sys.path de pytest tim duoc package."""

import sys
from pathlib import Path

# Them src/ vao dau sys.path de import olist_doanh_thu hoat dong ma khong can cai pip
sys.path.insert(0, str(Path(__file__).parent / "src"))
