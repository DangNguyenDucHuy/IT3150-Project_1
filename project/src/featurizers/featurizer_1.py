import yaml
import os
import shutil
from config import PRODUCTION_ENV, DATA_SILVER_ROBOFLOW_DIR, DATA_GOLD_DATASET_1


def featurizer_1(
    input_dir: str = os.path.join(DATA_SILVER_ROBOFLOW_DIR, "viktor-ng_chinese-chess-rtpmq_1"),
    output_dir: str = DATA_GOLD_DATASET_1,
    save_data: bool = PRODUCTION_ENV,
):
    # NOTE: Copy pasta, no changes needed now
    if save_data:
        shutil.copytree(
            src=input_dir,
            dst=output_dir,
            dirs_exist_ok=True
        )
    
    # Update yaml's field (path)
    with open(os.path.join(output_dir, "data.yaml"), "r") as f:
        yaml_content = f.read()

    yaml_data = yaml.safe_load(yaml_content)
    yaml_data["path"] = output_dir
    
    if "valid" in yaml_data:
        yaml_data["val"] = yaml_data.pop("valid")
    
    if save_data:
        with open(os.path.join(output_dir, "data.yaml"), "w") as f:
            yaml.dump(yaml_data, f, sort_keys=False)
    
    