import sys
import os
import shutil

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from detector import load_model

# Pre-warm YOLO model so WebSocket tests don't hang on cold start
load_model()


def pytest_sessionfinish(session, exitstatus):
    """Clean up uploaded test files to avoid filling /tmp."""
    upload_dir = os.path.join("/tmp", "framedetector_uploads")
    if os.path.isdir(upload_dir):
        for f in os.listdir(upload_dir):
            fp = os.path.join(upload_dir, f)
            if os.path.isfile(fp):
                os.remove(fp)
