import traceback
import logging
import warnings
import sys

# Suppress Streamlit bare-mode and fpdf warnings to prevent the terminal from being flooded with "errors"
warnings.filterwarnings("ignore")
logging.getLogger("streamlit").setLevel(logging.ERROR)
logging.getLogger("streamlit.runtime.scriptrunner_utils.script_run_context").setLevel(logging.ERROR)
logging.getLogger("streamlit.elements.lib.utils").setLevel(logging.ERROR)

try:
    import app
    print("Test passed: app loaded successfully without errors!")
except Exception as e:
    traceback.print_exc()
except BaseException as e:
    # RerunException is expected behavior from st.rerun() in app.py when imported
    if "RerunException" not in type(e).__name__:
        print(f"BaseException: {type(e).__name__} - {str(e)}")
