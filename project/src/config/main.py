import os
from dotenv import load_dotenv

load_dotenv()


# === Environment variables

DEBUG = (os.getenv("DEBUG").lower() == "true")
PRODUCTION_ENV = (os.getenv("PRODUCTION_ENV").lower() == "true")
FFMPEG_PATH = os.getenv("FFMPEG_PATH")
YTDLP_VIDEO_RESOLUTION = int(os.getenv("YTDLP_VIDEO_RESOLUTION") or 720)
ROBOFLOW_API_KEY = os.getenv("ROBOFLOW_API_KEY")



# === Directories and paths

# NOTE: Define absolute Current Working Directory path by using relative path: ../../../project
CWD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Folder lv1
DATA_DIR = os.path.join(CWD, "data")
MODELS_DIR = os.path.join(CWD, "models")
RESULTS_DIR = os.path.join(CWD, "results")

# Folder lv2
DATA_SOURCES_DIR = os.path.join(DATA_DIR, "sources")
DATA_BRONZE_DIR = os.path.join(DATA_DIR, "bronze")
DATA_SILVER_DIR = os.path.join(DATA_DIR, "silver")
DATA_GOLD_DIR = os.path.join(DATA_DIR, "gold")

# Folder lv3
DATA_BRONZE_YOUTUBE_DIR = os.path.join(DATA_BRONZE_DIR, "youtube")
DATA_BRONZE_ROBOFLOW_DIR = os.path.join(DATA_BRONZE_DIR, "roboflow")

DATA_SILVER_YOUTUBE_DIR = os.path.join(DATA_SILVER_DIR, "youtube")
DATA_SILVER_ROBOFLOW_DIR = os.path.join(DATA_SILVER_DIR, "roboflow")

DATA_GOLD_DATASET_1 = os.path.join(DATA_GOLD_DIR, "dataset_1")
DATA_GOLD_DATASET_2 = os.path.join(DATA_GOLD_DIR, "dataset_2")


