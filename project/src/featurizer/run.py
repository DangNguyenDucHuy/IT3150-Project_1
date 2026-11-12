from config import PRODUCTION_ENV
from .featurizer_1 import featurizer_1


def run_featurizer():
    featurizer_1(save_data=PRODUCTION_ENV)


if __name__ == "__main__":
    run_featurizer()
