import os
import numpy as np
import matplotlib.pyplot as plt
import yaml
import cv2
from cv2.typing import MatLike

from config import (
    DEBUG,
    CLASS_ALIASES,
)


# NOTE: Used for EDA
def eda_check_frame_changed(
    cur_frame: MatLike, 
    last_frame: MatLike, 
    pixel_changed_threshold: int = 0,
):
    pixel_changes = cur_frame - last_frame
    pixel_diffs = pixel_changes != 0
    pixel_changed_count = np.sum(pixel_diffs)
    
    total_pixels = cur_frame.shape[0] * cur_frame.shape[1]
    
    # print(f"Shape: {cur_frame.shape[0] * cur_frame.shape[1]}")
    # print(f"Pixel changed count: {pixel_changed_count}")
    # print(f"Changed percent: {pixel_changed_count / total_pixels}")

    pixels_changed_amounts = [np.sum(pixel_changes == i) for i in range(256)]
    
    # fig, ax = plt.subplots()
    # ax.bar(list(range(256)), pixels_changed_amounts)
    # ax.boxplot(pixel_changes.flatten())
    
    # fig.savefig("D:/huy/DaiHoc/MonHoc/2026.1/IT3150 - Project I/project/docs/figures/eda-youtube_video-boxplot.png")
    # plt.show()
    
    import pandas as pd
    
    df = pd.DataFrame({ "x": list(range(256)), "y": pixels_changed_amounts })
    # print(df.describe())
    
    q3_change_threshold = df.quantile(q=0.75)
    q3_change_threshold = q3_change_threshold["x"]
    
    pixel_changed_exceed_q3_count = np.sum((pixel_changes > q3_change_threshold))
    pixel_changed_exceed_q3_percent = pixel_changed_exceed_q3_count / total_pixels
    # print(f"Pixel changed exceed Q3 count: {pixel_changed_exceed_q3_count}")
    # print(f"Changed exceed Q3 percent: {pixel_changed_exceed_q3_percent}")
    
    exceed_q3_pixels = (pixel_changes > q3_change_threshold) * 255
    
    # cv2.imwrite("D:/huy/DaiHoc/MonHoc/2026.1/IT3150 - Project I/project/docs/figures/eda-youtube_video-exceed_q3.png", exceed_q3_pixels.astype(np.uint8))
    
    # cv2.imshow("Exceed Q3 pixels", exceed_q3_pixels.astype(np.uint8))
    # cv2.waitKey(0)
    # cv2.destroyAllWindows()

    return pixel_changed_exceed_q3_percent
    return (pixel_changed_count / total_pixels)
    return (pixel_changed_count > pixel_changed_threshold)



def remap_class_indexes(
    raw_classes: list[str],
    class_aliases: dict[str, list[str]] = CLASS_ALIASES,
) -> dict[int, int] | None:
    # Convert from raw index to new index (based on the class_aliases)
    class_index_map = {}
    
    for raw_idx, raw_cls in enumerate(raw_classes):
        for alias_idx, alias_list in enumerate(class_aliases.values()):
            if class_index_map.get(raw_idx):
                break
            
            if raw_cls in alias_list:
                class_index_map[raw_idx] = alias_idx
        
        if class_index_map.get(raw_idx) is None:
            if DEBUG:
                print(f"[Warning] Class alias not found: {raw_idx} - {raw_cls}")
    
    return class_index_map



def remap_label_file_classes(
    input_path: str,
    class_index_map: dict[int, int],
) -> list[str]:
    lines = []
    
    with open(input_path, "r") as f:
        for line in f.readlines():
            numbers = line.strip().split(" ")
            
            # First number is class idx
            raw_class_idx = int(numbers[0])
            new_class_idx = class_index_map.get(raw_class_idx)
            
            # If raw class can't be remapped -> skip the line
            if new_class_idx is None:
                continue
            
            numbers[0] = str(new_class_idx)
            numbers.append("\n")

            lines.append(" ".join(numbers))
    
    return lines



def generate_yaml_content(
    dataset_dir: str,
    classes: list[str],
    split_names: list[str],
) -> dict[str, str | list[str] | int]:
    split_dict = {
        name: f"images/{name}" 
        for name in split_names
    }
    yaml_content = {
        "path": dataset_dir,
        "names": classes,
        "nc": len(classes),
        **split_dict
    }
    return yaml_content



def count_files(directory: str):
    if not os.path.exists(directory):
        if DEBUG:
            print(f"[Warning] Directory doesn't exist - path: {directory}")
        return 0
    
    count = sum(
        1 for entry in os.listdir(directory)
        if os.path.isfile(os.path.join(directory, entry))
    )

    return count

