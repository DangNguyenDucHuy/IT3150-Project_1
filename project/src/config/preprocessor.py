import os
from .main import DATA_SILVER_YOUTUBE_DIR, DATA_SILVER_ROBOFLOW_DIR



# === General

# NOTE: Mapping from raw datasets' diffrent classes to consistent classes
CLASS_ALIASES: dict[str, list[str]] = {
    "black_general": ["black_general", "black-general"],
    "black_advisor": ["black_advisor", "black-advisor"],
    "black_elephant": ["black_elephant", "black-elephant"],
    "black_horse": ["black_horse", "black-horse"],
    "black_chariot": ["black_chariot", "black-chariot"],
    "black_cannon": ["black_cannon", "black-cannon"],
    "black_soldier": ["black_soldier", "black-soldier"],
    "red_general": ["red_general", "red-general"],
    "red_advisor": ["red_advisor", "red-advisor"],
    "red_elephant": ["red_elephant", "red-elephant"],
    "red_horse": ["red_horse", "red-horse"],
    "red_chariot": ["red_chariot", "red-chariot"],
    "red_cannon": ["red_cannon", "red-cannon"],
    "red_soldier": ["red_soldier", "red-soldier"],
}
CLASS_INDEX_TO_NAME = list(CLASS_ALIASES.keys())



# === YOUTUBE

EXTRACT_FRAME_INTERVAL_SECONDS = 1
FRAME_FILENAME_NUMBER_DIGITS = 7

DATA_SILVER_YOUTUBE_FRAMES_DIR = os.path.join(DATA_SILVER_YOUTUBE_DIR, "frames")
DATA_SILVER_YOUTUBE_ANNOTATIONS_DIR = os.path.join(DATA_SILVER_YOUTUBE_DIR, "annotations")
DATA_SILVER_YOUTUBE_METADATA_PATH = os.path.join(DATA_SILVER_YOUTUBE_DIR, "metadata.csv")



# === ROBOFLOW

DATA_SILVER_ROBOFLOW_METADATA_PATH = os.path.join(DATA_SILVER_ROBOFLOW_DIR, "metadata.csv")

