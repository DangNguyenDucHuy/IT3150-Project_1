import pandas as pd
import yaml
import os
import shutil
from config import DEBUG, PRODUCTION_ENV, DATA_SILVER_ROBOFLOW_METADATA_PATH, DATA_GOLD_DATASET_2


def featurizer_2(
    input_path: str = DATA_SILVER_ROBOFLOW_METADATA_PATH,
    output_dir: str = DATA_GOLD_DATASET_2,
    save_data: bool = PRODUCTION_ENV,
):
    df = pd.read_csv(input_path)
    
    # Unified YAML structure
    unified_yaml = {
        "path": output_dir,
        "train": "train/images",
        "val": "val/images",
        "test": "test/images",
        "nc": 0,
        "names": {},
    }
    
    # Mapping for Roboflow splits to standard YOLO splits
    split_map = {
        "train": "train",
        "valid": "val",
        "val": "val",
        "test": "test",
    }
    
    for idx, row in df.iterrows():
        cur_input_dir = row["save_dir"]
        if not os.path.exists(cur_input_dir):
            if DEBUG:
                print(f"[Warning] Input dir not exist: {cur_input_dir}")
            continue
        
        # Load individual yaml's names/classes
        yaml_path = os.path.join(cur_input_dir, "data.yaml")
        if os.path.exists(yaml_path):
            with open(yaml_path, "r") as f:
                cur_yaml = yaml.safe_load(f)
            
            if "names" in cur_yaml:
                if isinstance(cur_yaml["names"], list):
                    for i, name in enumerate(cur_yaml["names"]):
                        unified_yaml["names"][i] = name
                elif isinstance(cur_yaml["names"], dict):
                    unified_yaml["names"].update(cur_yaml["names"])
        
        if save_data:
            # Structure in cur_input_dir:
            # images/train, images/valid, images/test
            # labels/train, labels/valid, labels/test
            for sub in ["images", "labels"]:
                src_sub_dir = os.path.join(cur_input_dir, sub)
                if not os.path.exists(src_sub_dir):
                    continue
                
                for src_split, dst_split in split_map.items():
                    src_split_path = os.path.join(src_sub_dir, src_split)
                    if not os.path.exists(src_split_path):
                        continue
                    
                    # Target: output_dir/train/images, etc.
                    # We want structure: remain structure (images/labels and train/val/test)
                    # User said: merge them, remain structure (images/labels and train/val/test)
                    # Standard structure is usually dataset/images/train or dataset/train/images.
                    # Based on "images/labels and train/val/test", I will use:
                    # output_dir/images/train
                    # output_dir/labels/train
                    
                    dst_path = os.path.join(output_dir, sub, dst_split)
                    os.makedirs(dst_path, exist_ok=True)
                    
                    for item in os.listdir(src_split_path):
                        s = os.path.join(src_split_path, item)
                        d = os.path.join(dst_path, item)
                        if os.path.isdir(s):
                            shutil.copytree(s, d, dirs_exist_ok=True)
                        else:
                            shutil.copy2(s, d)

    # Finalize unified YAML
    unified_yaml["names"] = dict(sorted(unified_yaml["names"].items()))
    unified_yaml["nc"] = len(unified_yaml["names"])
    
    # Update paths in YAML to match the actual created structure
    unified_yaml["train"] = "images/train"
    unified_yaml["val"] = "images/val"
    unified_yaml["test"] = "images/test"
    
    if save_data:
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(output_dir, "data.yaml"), "w") as f:
            yaml.dump(unified_yaml, f, sort_keys=False)
    
    if DEBUG:
        print(f"[Info] Merged datasets into: {output_dir}")
    
    