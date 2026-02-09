import streamlit.web.cli as stcli
import os, sys

def resolve_path(path):
    if getattr(sys, "frozen", False):
        # If the 'frozen' flag is set, we are in bundled-app mode!
        basedir = sys._MEIPASS
    else:
        # Normal development mode
        basedir = os.path.dirname(__file__)
    return os.path.join(basedir, path)

if __name__ == "__main__":
    # Point to your main.py file
    app_path = resolve_path("main.py")
    
    # Create the command that mimics "streamlit run main.py"
    sys.argv = [
        "streamlit",
        "run",
        app_path,
        "--global.developmentMode=false",
        "--server.maxUploadSize=2000",
    ]
    
    # Launch the app
    sys.exit(stcli.main())