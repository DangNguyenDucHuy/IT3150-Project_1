import os
import time
import pandas as pd
from roboflow import Roboflow

from config import (
    DEBUG,
    PRODUCTION_ENV,
    ROBOFLOW_API_KEY,
    DATA_SOURCES_ROBOFLOW_IMAGES_PATH,
    DATA_BRONZE_ROBOFLOW_DIR,
)

def roboflow_collector(
    input_path: str = DATA_SOURCES_ROBOFLOW_IMAGES_PATH,
    output_dir: str = DATA_BRONZE_ROBOFLOW_DIR,
    save_data: bool = PRODUCTION_ENV
) -> pd.DataFrame:
    # Read input
    df = pd.read_csv(input_path)
    
    # Setup roboflow lib
    rf = Roboflow(api_key=ROBOFLOW_API_KEY)
    
    # Metadata
    metadata_cols = [
        "dataset_name", "workspace", "project", "version", "format", 
        "download_time_seconds", "save_dir"
    ]
    metadata_rows = []
    
    
    for idx, row in df.iterrows():
        dataset_name = f"{row["workspace"]}_{row["project"]}_{row["version"]}"

        save_dir = ""
        elapsed_time = 0.0

        if save_data:
            save_dir = os.path.join(output_dir, dataset_name)
            os.makedirs(save_dir, exist_ok=True)

            start_time = time.monotonic()

            dataset_info = rf.workspace(row["workspace"]).project(row["project"]).version(row["version"])
            dataset = dataset_info.download(
                model_format=row["format"],
                location=save_dir,
                overwrite=True,
            )
            
            if DEBUG:
                print(f"Saved at: {dataset.location}")
            
            elapsed_time = time.monotonic() - start_time
        
        metadata_rows.append({
            "dataset_name": dataset_name,
            "workspace": row["workspace"],
            "project": row["project"],
            "version": row["version"],
            "format": row["format"],
            "download_time_seconds": elapsed_time,
            "save_dir": save_dir,
        })
    
    
    metadata_df = pd.DataFrame(metadata_rows, columns=metadata_cols)
    
    if save_data:
        metadata_df.to_csv(os.path.join(output_dir, "metadata.csv"))
    
    return metadata_df
