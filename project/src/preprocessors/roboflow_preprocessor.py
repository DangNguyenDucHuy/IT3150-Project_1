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
    test_dir = test_dir if os.path.exists(test_dir) else ""
    
    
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
    
    
    # Collect image-label pairs
    image_label_pairs = []

    for split_name, input_split_dir in zip(split_names, input_split_dirs):
        images_dir = os.path.join(input_split_dir, "images")
        labels_dir = os.path.join(input_split_dir, "labels")

        if not (os.path.exists(images_dir) and os.path.exists(labels_dir)):
            if DEBUG:
                print(f"[Warning] Missing directories: {split_name}")
            continue

        images = {
            os.path.splitext(f.name)[0]: f
            for f in os.scandir(images_dir)
            if f.is_file()
        }

        labels = {
            os.path.splitext(f.name)[0]: f
            for f in os.scandir(labels_dir)
            if f.is_file()
        }

        # Match images with labels by filename
        for filename, image_filepath in images.items():
            label_filepath = labels.get(filename)

            if label_filepath is not None:
                image_label_pairs.append((image_filepath, label_filepath))


    # Shuffle and split
    if split_ratio:
        random.shuffle(image_label_pairs)

        total = len(image_label_pairs)

        split_sizes = {
            name: int(ratio * total)
            for name, ratio in split_ratio.items()
        }

        # Distribute remaining files to avoid losing samples
        remaining = total - sum(split_sizes.values())

        for name in split_ratio:
            if remaining <= 0:
                break
            split_sizes[name] += 1
            remaining -= 1

        cursor = 0

        for split_name, split_size in split_sizes.items():
            selected_pairs = image_label_pairs[cursor:cursor + split_size]
            cursor += split_size

            for image_filepath, label_filepath in selected_pairs:
                image_saved_path = os.path.join(
                    output_dir, "images", split_name, image_filepath.name
                )
                label_saved_path = os.path.join(
                    output_dir, "labels", split_name, label_filepath.name
                )

                if save_data:
                    shutil.copy2(image_filepath.path, image_saved_path)
                    shutil.copy2(label_filepath.path, label_saved_path)

                    label_content_lines = remap_label_file_classes(
                        label_saved_path, class_idx_mapping
                    )

                    with open(label_saved_path, "w") as f:
                        f.writelines(label_content_lines)

    # else:
    #     # TODO: Keep original splits
    #     for image_filepath, label_filepath in image_label_pairs:
    #         # This branch can be adapted to preserve original split names.
    #         pass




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

