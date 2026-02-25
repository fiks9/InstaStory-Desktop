import sys
from pathlib import Path

# Add the directory to Python path to ensure module imports work smoothly
current_dir = Path(__file__).parent
if str(current_dir) not in sys.path:
    sys.path.append(str(current_dir))

from app import InstagramDownloaderApp

if __name__ == "__main__":
    app = InstagramDownloaderApp()
    app.mainloop()
