import os
import cv2

from config import (
    DEBUG,
    CLASS_INDEX_TO_NAME,
)



# === Config for cv2 (can be edited based on preferences)

BOX_COLOR = (0, 255, 0)             # green
BOX_SELECTED_COLOR = (255, 0, 0)    # blue
BOX_THICKNESS = 2
FONT = cv2.FONT_HERSHEY_SIMPLEX
FONT_COLOR = (255, 255, 255)        # white
FONT_SCALE = 0.6
FONT_THICKNESS = 1



# === Types

# TODO: Only handle YOLO format for now
# NOTE: BoxType represents both raw box (cls, x1, y1, x2, y2) and yolo format box (cls, center_x, center_y, w, h)
type BoxType = tuple[int, float, float, float, float]





# === Utils

def _convert_box_raw_to_yolo(box: BoxType, image_size: tuple[int, int]):
    """
    Params:
    + box: (class, x1, y1, x2, y2)
    + image_size: (height, width)
    Output:
    + converted_box: (class, center_x, center_y, box_width, box_height)
    """
    
    class_idx, x1, y1, x2, y2 = box
    image_height, image_width = image_size
    
    xmin = min(x1, x2)
    xmax = max(x1, x2)
    ymin = min(y1, y2)
    ymax = max(y1, y2)
    
    box_width = xmax - xmin
    box_height = ymax - ymin
    xcenter = xmin + box_width / 2
    ycenter = ymin + box_height / 2 
    
    xcenter /= image_width
    ycenter /= image_height
    box_width /= image_width
    box_height /= image_height
    
    converted_box = (class_idx, xcenter, ycenter, box_width, box_height)
    return converted_box



def _convert_box_yolo_to_raw(box: BoxType, image_size: tuple[int, int]):
    """
    Params:
    + box: (class, center_x, center_y, box_width, box_height)
    + image_size: (height, width)
    Output:
    + converted_box: (class, x1, y1, x2, y2)
    """
    class_idx, xcenter, ycenter, box_width, box_height = box
    image_height, image_width = image_size

    abs_xcenter = xcenter * image_width
    abs_ycenter = ycenter * image_height
    abs_width = box_width * image_width
    abs_height = box_height * image_height

    x1 = int(round(abs_xcenter - abs_width / 2))
    y1 = int(round(abs_ycenter - abs_height / 2))
    x2 = int(round(abs_xcenter + abs_width / 2))
    y2 = int(round(abs_ycenter + abs_height / 2))

    x1 = max(0, min(x1, image_width - 1))
    y1 = max(0, min(y1, image_height - 1))
    x2 = max(0, min(x2, image_width - 1))
    y2 = max(0, min(y2, image_height - 1))

    converted_box = (int(class_idx), x1, y1, x2, y2)
    return converted_box



def _cv2_draw_box(
    image: cv2.typing.MatLike, 
    box: BoxType, 
    is_label_hidden: bool = False,
    is_selected: bool = False,
):
    """
    Draw a bounding box with label on a cv2 image.  
    Box format: (class, x1, y1, x2, y2)
    """
    
    cls, x1, y1, x2, y2 = box
    
    cls_name = "???"
    if (cls is not None) and (0 <= cls < len(CLASS_INDEX_TO_NAME)):
        cls_name = CLASS_INDEX_TO_NAME[cls]
    
    text = f"{"" if cls is None else cls} - {cls_name}"

    # Draw box
    box_color = BOX_SELECTED_COLOR if is_selected else BOX_COLOR
    cv2.rectangle(image, (x1, y1), (x2, y2), box_color, BOX_THICKNESS)
    
    if not is_label_hidden:
        # Calculate background tag coordinates (handle edge case if box is near top of image)
        (text_w, text_h), baseline = cv2.getTextSize(text, FONT, FONT_SCALE, FONT_THICKNESS)

        pad = 4
        tag_h = text_h + baseline + pad
        if y1 - tag_h >= 0:
            # Place label above the box
            tag_y1, tag_y2 = y1 - tag_h, y1
            text_y = y1 - baseline - (pad // 2)
        else:
            # If box touches top edge, place label inside the top of the box so it isn't cut off
            tag_y1, tag_y2 = y1, y1 + tag_h
            text_y = y1 + text_h + (pad // 2)
        
        # Draw filled background rectangle for the label (text)
        cv2.rectangle(image, (x1, tag_y1), (x1 + text_w + pad * 2, tag_y2), box_color, -1)

        # Draw white text on top of the filled tag
        cv2.putText(
            image, text, (x1 + pad, text_y),
            FONT, FONT_SCALE, FONT_COLOR, FONT_THICKNESS, cv2.LINE_AA
        )



# TODO: Only handle YOLO format for now
def _get_annotations(label_path: str, image_size: tuple[int, int]) -> list[BoxType]:
    boxes = []
    
    if not os.path.exists(label_path):
        return boxes
    
    with open(label_path, "r") as f:
        for line in f.readlines():
            numbers = line.strip().split(" ")

            # TODO: Hardcode, assume label follow yolov8 format
            if len(numbers) != 5:
                continue
            
            class_idx, xcenter, ycenter, bwidth, bheight = numbers
            box = (int(class_idx), float(xcenter), float(ycenter), float(bwidth), float(bheight))

            converted_box = _convert_box_yolo_to_raw(box, image_size)
            boxes.append(converted_box)
    
    return boxes



# TODO: Only handle YOLO format for now
def _generate_label(raw_boxes: list[BoxType], image_size: tuple[int, int]):
    label_text = ""
    
    for box in raw_boxes:
        cls = box[0]
        if cls is None or not (0 <= cls < len(CLASS_INDEX_TO_NAME)):
            if DEBUG:
                print(f"[Warning] Invalidate class ({cls}) - Box skipped")
            continue
        
        converted_box = _convert_box_raw_to_yolo(box, image_size)
        class_idx, xcenter, ycenter, bwidth, bheight = converted_box
        
        # TODO: Hardcode precision (:6f)
        cur_label = f"{class_idx} {xcenter:6f} {ycenter:6f} {bwidth:6f} {bheight:6f}\n"
        label_text += cur_label
    
    return label_text
