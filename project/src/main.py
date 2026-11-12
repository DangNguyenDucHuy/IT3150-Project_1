from config.run import setup_config
from collectors.run import run_collector
from preprocessors.run import run_preprocessor
from featurizers.run import run_featurizer



def run_pipeline():
    # Setup
    setup_config()
    
    # Dataset
    run_collector()
    run_preprocessor()
    run_featurizer()

    # Experiments
    # ...


if __name__ == "__main__":
    run_pipeline()
