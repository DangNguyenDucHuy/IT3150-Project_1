import os
import shutil
import random
import yaml
import pandas as pd

from config import (
    DEBUG, PRODUCTION_ENV,
    DATA_BRONZE_ROBOFLOW_METADATA_PATH,
    DATA_SILVER_ROBOFLOW_DIR,
    CLASS_ALIASES,
)
from .utils import (
    generate_yaml_content, 
    count_files, 
    remap_class_indexes,
    remap_label_file_classes,
)


DATASET_SPLIT_RATIO = {
    "train": 0.8,
    "valid": 0.1,
    "test": 0.1,
}



def _handle_format_yolov8(
    input_dir: str,
    output_dir: str,
    split_ratio: dict[str, float] | None = None,
    save_data: bool = PRODUCTION_ENV,
) -> None:
    # Handle yaml config
    input_yaml_path = os.path.join(input_dir, "data.yaml")
    if not os.path.exists(input_yaml_path):
        if DEBUG:
            print("[Error] data.yaml not found")
        return
    
    with open(input_yaml_path, "r") as f:
        input_yaml_content = f.read()
    
    output_yaml_content = generate_yaml_content(
        dataset_dir=output_dir,
        classes=list(CLASS_ALIASES.keys()),
        split_names=[name for name in split_ratio.keys() if split_ratio[name] > 0.0]
    )

    output_yaml_path = os.path.join(output_dir, "data.yaml")
    
    if save_data:
        os.makedirs(output_dir, exist_ok=True)
        with open(output_yaml_path, "w") as f:
            yaml.dump(output_yaml_content, f, sort_keys=False)
    
    
    # Handle classes remapping in labels .txt file
    input_yaml_data = yaml.safe_load(input_yaml_content)
    raw_classes = input_yaml_data.get("names")
    class_idx_mapping = remap_class_indexes(raw_classes)
    

    # Define dirs
    train_dir = os.path.join(input_dir, "train")
    valid_dir = os.path.join(input_dir, "valid")
    test_dir = os.path.join(input_dir, "test")
    
    train_dir = train_dir if os.path.exists(train_dir) else ""
    valid_dir = valid_dir if os.path.exists(valid_dir) else ""
    test_dir = test_dir if os.path.exists(valid_dir) else ""
    
    
    # Handle splits 
    split_names = ["train", "valid", "test"]
    input_split_dirs = [train_dir, valid_dir, test_dir]
    
    total_files_limit = sum([
        count_files(os.path.join(sd, "images")) 
        for sd in input_split_dirs
    ])
    
    if split_ratio:
        split_saved_limit = { 
            name: int(ratio * total_files_limit)
            for name, ratio in split_ratio.items()
        }
        
    
    # Setup dirs
    os.makedirs(os.path.join(output_dir, "images"), exist_ok=True)
    os.makedirs(os.path.join(output_dir, "labels"), exist_ok=True)
    
    for split_name in split_names:
        os.makedirs(os.path.join(output_dir, "images", split_name), exist_ok=True)
        os.makedirs(os.path.join(output_dir, "labels", split_name), exist_ok=True)
    
    
    # Handle shuffle (or keep) images    
    for split_name, input_split_dir in zip(split_names, input_split_dirs):
        images_dir = os.path.join(input_split_dir, "images")
        labels_dir = os.path.join(input_split_dir, "labels")

        # Check folders exist
        if not (os.path.exists(images_dir) and os.path.exists(labels_dir)):
            if DEBUG:
                print(f"[Warning] {split_name}: `images/` = {os.path.exists(images_dir)} || `labels/` = {os.path.exists(labels_dir)}")
            continue
        
        # For each image and label
        for image_filepath, label_filepath in zip(os.scandir(images_dir), os.scandir(labels_dir)):

            # Save to random path (based on the ratio) 
            if split_ratio:
                if total_files_limit > 0:
                    selected_split_name = random.choices(
                        population=split_names,
                        weights=[
                            float(lim / total_files_limit) 
                            for lim in split_saved_limit.values()
                        ],
                        k=1
                    )[0]
                    
                    split_saved_limit[selected_split_name] -= 1
                    total_files_limit -= 1
                else:
                    # Edge case: int() may not be converted correctly
                    selected_split_name = split_name
                
                image_saved_path = os.path.join(output_dir, "images", selected_split_name, image_filepath.name)
                label_saved_path = os.path.join(output_dir, "labels", selected_split_name, label_filepath.name)
                
            # Otherwise copy pasta
            else:
                image_saved_path = os.path.join(output_dir, "images", split_name, image_filepath.name)
                label_saved_path = os.path.join(output_dir, "labels", split_name, label_filepath.name)
            
            # Copy image and label
            if save_data:
                shutil.copy2(src=image_filepath.path, dst=image_saved_path)
                shutil.copy2(src=label_filepath.path, dst=label_saved_path)

                # NOTE: Handle remap class index of label file
                label_content_lines = remap_label_file_classes(label_saved_path, class_idx_mapping)

                with open(label_saved_path, "w") as f:
                    f.writelines(label_content_lines)




def roboflow_preprocessor(
    input_path: str = DATA_BRONZE_ROBOFLOW_METADATA_PATH,
    output_dir: str = DATA_SILVER_ROBOFLOW_DIR,
    save_data: bool = PRODUCTION_ENV,
) -> pd.DataFrame:
    # Read input (.csv)
    df = pd.read_csv(input_path)
    
    metadata_cols = ["dataset_name", "format", "split_ratio", "save_dir"]
    metadata_rows = []
    

    for idx, row in df.iterrows():
        # TODO: Move the format name to `config/` later
        if row["format"] == "yolov8":
            save_dir = os.path.join(output_dir, row["dataset_name"])
            split_ratio = DATASET_SPLIT_RATIO if save_data else None
            
            _handle_format_yolov8(
                input_dir=row["save_dir"],
                output_dir=save_dir,
                split_ratio=split_ratio,
                save_data=save_data,
            )
            
            metadata_rows.append({
                "dataset_name": row["dataset_name"],
                "format": row["format"],
                "split_ratio": split_ratio,
                "save_dir": save_dir,
            })
        
        else:
            if DEBUG:
                print(f"[Warning] Unsupported format: {row["format"]}")
    
    
    # Metadata
    metadata_df = pd.DataFrame(metadata_rows, columns=metadata_cols)

    if save_data:
        metadata_df.to_csv(os.path.join(output_dir, "metadata.csv"))
    
    return metadata_df

