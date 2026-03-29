import sys
from unittest.mock import MagicMock

# Mock streamlit before importing app
sys.modules['streamlit'] = MagicMock()
sys.modules['streamlit.components.v1'] = MagicMock()
sys.modules['streamlit.runtime'] = MagicMock()
sys.modules['pandas'] = MagicMock()
sys.modules['plotly'] = MagicMock()
sys.modules['plotly.graph_objects'] = MagicMock()
sys.modules['fpdf'] = MagicMock()

try:
    import app
    print("App imported successfully without basic errors.")
except Exception as e:
    import traceback
    traceback.print_exc()
