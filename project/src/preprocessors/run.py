from config import PRODUCTION_ENV
from .youtube_preprocessor import youtube_preprocessor
from .roboflow_preprocessor import roboflow_preprocessor


def run_preprocessor():
    # youtube_preprocessor(save_data=PRODUCTION_ENV)
    roboflow_preprocessor(save_data=PRODUCTION_ENV)


if __name__ == "__main__":
    run_preprocessor()
