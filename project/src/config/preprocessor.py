import os
from .main import DATA_SILVER_YOUTUBE_DIR, DATA_SILVER_ROBOFLOW_DIR



# === General

# NOTE: Mapping from raw datasets' diffrent classes to consistent classes
CLASS_ALIASES: dict[str, list[str]] = {
    "black_general": ["black_general", "black-general", "chess-black-king", "b_general"],
    "black_advisor": ["black_advisor", "black-advisor", "chess-black-guard", "b_knight"],
    "black_elephant": ["black_elephant", "black-elephant", "chess-black-elephant", "b_minister"],
    "black_horse": ["black_horse", "black-horse", "chess-black-horse", "b_horse"],
    "black_chariot": ["black_chariot", "black-chariot", "chess-black-car", "b_car"],
    "black_cannon": ["black_cannon", "black-cannon", "chess-black-cannon", "b_gun"],
    "black_soldier": ["black_soldier", "black-soldier", "chess-black-soldier", "b_soldier"],
    "red_general": ["red_general", "red-general", "chess-red-king"],
    "red_advisor": ["red_advisor", "red-advisor", "chess-red-guard", "red_knight"],
    "red_elephant": ["red_elephant", "red-elephant", "chess-red-elephant", "red_minister"],
    "red_horse": ["red_horse", "red-horse", "chess-red-horse"],
    "red_chariot": ["red_chariot", "red-chariot", "chess-red-car", "red_car"],
    "red_cannon": ["red_cannon", "red-cannon", "chess-red-cannon", "red_gun"],
    "red_soldier": ["red_soldier", "red-soldier", "chess-red-soldier"],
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

