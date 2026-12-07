"""Run the separately frozen post-core extension; no original result changes."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
import simulate
simulate.SEED=748271
simulate.run(root)
