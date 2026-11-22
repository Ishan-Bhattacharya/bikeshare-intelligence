from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.database import test_database_connection

if __name__ == "__main__":
    test_database_connection()