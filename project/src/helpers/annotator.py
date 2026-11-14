import os
import cv2

from config import (
    DEBUG, PRODUCTION_ENV,
    DATA_SILVER_YOUTUBE_FRAMES_DIR, DATA_SILVER_YOUTUBE_ANNOTATIONS_DIR,
    CLASS_INDEX_TO_NAME,
)


# === Annotator config (can be edited depends on preferences)
BOX_COLOR = (0, 255, 0)
BOX_SELECTED_COLOR = (255, 0, 0)
BOX_THICKNESS = 2
FONT = cv2.FONT_HERSHEY_SIMPLEX
FONT_COLOR = (255, 255, 255)
FONT_SCALE = 0.6
FONT_THICKNESS = 1

HOTKEY_DRAW = "d"
HOTKEY_EDIT = "e"
HOTKEY_HIDE = "h"
HOTKEY_CLASSIFY = "c"

# If the click position < margin -> allow edit 
EDIT_MOUSE_MARGIN = 10


class Features:
    # Problem: Boxes may overlap each others, hard to draw exactly current box
    # Solution: Hide other boxes while drawing current boxes
    HIDE_OTHERS = "hide_others"
    
    # Problem: After each move, only 1-2 pieces changed, and the others (~30 pieces) stay still
    # Solution: Copy boxes from previous image if current image hasn't been annotated yet
    PREV_DUPLICATE = "prev_duplicate"   


# Add/remove features by commenting
FEATURES = [
    Features.HIDE_OTHERS,
    Features.PREV_DUPLICATE,
]




# === Constants
CV2_WINDOW_NAME = "Annotator"

# TODO: Current ord keys only support Windows OS
ORD_KEYS: dict[str, int] = {
    "backspace": 8,
    "tab": 9,
    "enter": 13,
    "esc": 27,
}
RAW_ORD_KEYS: dict[str, int] = {
    "arrow_left": 2424832,
    "arrow_up": 2490368,
    "arrow_right": 2555904,
    "arrow_down": 2621440,
    "delete": 3014656,
}

# TODO: Only handle YOLO format for now
# NOTE: BoxType represents both raw box (x1, y1, x2, y2) and yolo format box (center_x, center_y, w, h)
type BoxType = tuple[int, float, float, float, float]

class Mode:
    DRAW = "draw"           # Drawing box
    EDIT = "edit"           # Select box to edit

class BoxEdge:
    ALL = "all"             # Move all the box instead of editing edge
    LEFT = "left"
    RIGHT = "right"
    UP = "up"
    DOWN = "down"



# === Variables
mode = Mode.DRAW

is_next = False
is_prev = False
is_exit = False
is_label_hidden = False
is_drawing = False

start_point: tuple[int, int] = None
end_point: tuple[int, int] = None
cur_box: BoxType = None

editing_edge = None
editing_box_idx = 0



# === Setup
def _get_nearest_edge(mouse_pos: tuple[int, int]):
    global cur_box

    _, x1, y1, x2, y2 = cur_box
    mx, my = mouse_pos
    
    dist_left = abs(mx - x1)
    dist_right = abs(mx - x2)
    dist_up = abs(my - y1)
    dist_down = abs(my - y2)
    
    min_dist = min(dist_left, dist_right, dist_up, dist_down)
    
    if (min_dist > EDIT_MOUSE_MARGIN):
        if (x1 <= mx <= x2) and (y1 <= my <= y2):
            return BoxEdge.ALL
        return None
    
    if min_dist == dist_left: return BoxEdge.LEFT
    if min_dist == dist_right: return BoxEdge.RIGHT
    if min_dist == dist_up: return BoxEdge.UP
    if min_dist == dist_down: return BoxEdge.DOWN
    
    return None

def _edit_box(mouse_pos: tuple[int, int]):
    global cur_box, editing_edge
    
    if editing_edge is None:
        return

    cls, x1, y1, x2, y2 = cur_box
    mx, my = mouse_pos

    if editing_edge == BoxEdge.LEFT: x1 = mx
    if editing_edge == BoxEdge.RIGHT: x2 = mx
    if editing_edge == BoxEdge.UP: y1 = my
    if editing_edge == BoxEdge.DOWN: y2 = my
    if editing_edge == BoxEdge.ALL:
        w = x2 - x1
        h = y2 - y1
        x1 = int(mx - w/2)
        x2 = int(mx + w/2)
        y1 = int(my - h/2)
        y2 = int(my + h/2)

    cur_box = (cls, x1, y1, x2, y2)

def _cv2_mouse_callback(event, x, y, flags, param):
    global mode, cur_box, start_point, end_point, editing_edge, is_drawing
    
    cur_cls = None if cur_box is None else cur_box[0]

    if mode == Mode.DRAW:
        if event == cv2.EVENT_LBUTTONDOWN:
            start_point = (x, y)
            end_point = (x, y)
            is_drawing = True
        elif event == cv2.EVENT_MOUSEMOVE and is_drawing:
            end_point = (x, y)
            cur_box = (cur_cls, start_point[0], start_point[1], end_point[0], end_point[1])
        elif event == cv2.EVENT_LBUTTONUP:
            end_point = (x, y)
            cur_box = (cur_cls, start_point[0], start_point[1], end_point[0], end_point[1])
            start_point = None
            end_point = None
            is_drawing = False
    
    if mode == Mode.EDIT:
        if event == cv2.EVENT_LBUTTONDOWN:
            editing_edge = _get_nearest_edge((x, y))
            is_drawing = True
        elif event == cv2.EVENT_MOUSEMOVE and is_drawing:
            _edit_box((x, y))
        elif event == cv2.EVENT_LBUTTONUP:
            _edit_box((x, y))
            editing_edge = None
            is_drawing = False


cv2.namedWindow(CV2_WINDOW_NAME)
cv2.setMouseCallback(CV2_WINDOW_NAME, _cv2_mouse_callback)



# TODO: Only handle YOLO format for now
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

# TODO: Only handle YOLO format for now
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



# TODO: Only handle YOLO format for now
def _get_annotation(label_path: str, image_size: tuple[int, int]) -> list[BoxType]:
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



def _cv2_draw_box(image: cv2.typing.MatLike, box: BoxType, is_selected: bool = False):
    global is_label_hidden
    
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



# === Handle annotations

def _annotate_image(
    image: cv2.typing.MatLike,
    saved_boxes: list[BoxType] = [],
    title: str = CV2_WINDOW_NAME,
) -> list[BoxType]:
    global cur_box, mode, editing_box_idx, is_next, is_prev, is_exit, is_label_hidden, is_drawing
    
    boxes = saved_boxes.copy()
    
    while True:
        display = image.copy()
        
        # Draw annotated boxes
        for idx, box in enumerate(boxes):
            # Draw editing box
            if mode == Mode.EDIT and idx == editing_box_idx and cur_box is not None:
                boxes[idx] = cur_box
                _cv2_draw_box(display, boxes[idx], is_selected=True)
                continue
            
            # Hide other boxes while drawing
            if Features.HIDE_OTHERS in FEATURES and is_drawing:
                continue

            # Draw normal boxes
            _cv2_draw_box(display, box)
        
        # Draw current box
        if mode == Mode.DRAW and cur_box is not None:
            _cv2_draw_box(display, cur_box, is_selected=True)
        
        # Show window
        subtitle = f"Mode: {mode}"
        if mode == Mode.DRAW:
            subtitle += f" | Box count: {len(boxes)}"
        if mode == Mode.EDIT:
            subtitle += f" | Selected box: {editing_box_idx+1}/{len(boxes)}"
        
        cv2.setWindowTitle(CV2_WINDOW_NAME, f"{title} | {subtitle}")
        cv2.imshow(CV2_WINDOW_NAME, display)
        
        # Check for keys
        raw_key = cv2.waitKeyEx(1)
        key = raw_key & 0xFF
        
        # Change modes
        if key == ord(HOTKEY_DRAW): 
            mode = Mode.DRAW
            cur_box = None
        elif key == ord(HOTKEY_EDIT): 
            mode = Mode.EDIT
            if len(boxes) == 0:
                if DEBUG:
                    print("[Warning] No boxes to edit, auto changed to Draw mode")
                mode = Mode.DRAW
                continue
            editing_box_idx = len(boxes) - 1
            cur_box = boxes[editing_box_idx]
        
        # Hide labels
        elif key == ord(HOTKEY_HIDE):
            is_label_hidden = not is_label_hidden
        
        # Classifying
        elif ord('0') <= key <= ord('9'):
            if cur_box is not None:
                cur_cls, x1, y1, x2, y2 = cur_box
                if cur_cls is None: cur_cls = ""
                new_cls = int(str(cur_cls) + str(key - ord('0')))
                cur_box = (new_cls, x1, y1, x2, y2)
                if mode == Mode.EDIT:
                    boxes[editing_box_idx] = cur_box
        elif key == ORD_KEYS["backspace"]:
            if cur_box is not None:
                cur_cls, x1, y1, x2, y2 = cur_box
                if cur_cls is None: continue
                new_cls = str(cur_cls)[:-1]
                new_cls = None if new_cls == "" else int(new_cls)
                cur_box = (new_cls, x1, y1, x2, y2)
        
        # Confirm current box
        elif key == ORD_KEYS["enter"]:
            if cur_box is None:
                continue
            
            cur_cls = cur_box[0]
            if cur_cls is None or not (0 <= cur_cls < len(CLASS_INDEX_TO_NAME)):
                if DEBUG:
                    print(f"[Warning] Invalid class ({cur_cls}). Failed to confirm")
                continue
            
            if mode == Mode.DRAW:
                boxes.append(cur_box)
            
            if mode == Mode.EDIT:
                mode = Mode.DRAW
            
            cur_box = None
            return boxes
        
        # Commands
        elif key == ORD_KEYS["esc"]:
            is_exit = True
        elif raw_key == RAW_ORD_KEYS["arrow_left"]:
            # Select next box
            if mode == Mode.EDIT:
                editing_box_idx -= 1
                if editing_box_idx < 0: editing_box_idx = len(boxes) - 1
                cur_box = boxes[editing_box_idx]
            # Move to next image
            else:
                is_prev = True
        elif raw_key == RAW_ORD_KEYS["arrow_right"]:
            # Select previous box
            if mode == Mode.EDIT:
                editing_box_idx += 1
                if editing_box_idx >= len(boxes): editing_box_idx = 0
                cur_box = boxes[editing_box_idx]
            # Move to previous image
            else:
                is_next = True
        elif raw_key == RAW_ORD_KEYS["delete"]:
            # Delete current box
            if mode == Mode.EDIT:
                if len(boxes) == 0: continue
                boxes.pop(editing_box_idx)
                if len(boxes) == 0: 
                    editing_box_idx = 0
                    cur_box = None
                else:
                    editing_box_idx -= 1
                    cur_box = boxes[editing_box_idx]
            if mode == Mode.DRAW:
                cur_box = None

        
        if is_prev or is_next or is_exit:
            return boxes



# TODO: Only handle yolov8 label format for now
def run_annotator(
    input_images_dir: str,
    output_labels_dir: str,
    save_data: bool = PRODUCTION_ENV,
):
    """
    Features:
    + Allow annotate by drawing bounding box
    + Check for each image, if labeled -> visualize the label
    + Allow edit bounding box
    """
    
    global is_next, is_prev, is_exit
    
    if not os.path.exists(input_images_dir):
        if DEBUG:
            print(f"[Error] Input dir not found: {input_images_dir}")
        return
    
    os.makedirs(output_labels_dir, exist_ok=True)
    
    # Print guides
    if DEBUG:
        print(f"""
[INFO] Annotator guide (and hotkeys)
+ Classes:
    - {"\n    - ".join([f"{idx} - {name}" for idx, name in enumerate(CLASS_INDEX_TO_NAME)])}
+ Features (automatically):
    - Hide others: Hide other boxes while drawing box
    - Prev Duplicate: Copy previous boxes if current image hasn't been annotated yet
+ Actions (manually): 
    1. Change mode: 
        - Draw ({HOTKEY_DRAW}) 
        - Edit ({HOTKEY_EDIT})
    2. Draw mode ({HOTKEY_DRAW}):
        - Draw box using mouse
        - Classify box ("0" - "9" and "Backspace") 
        - Confirm boxes ("Enter")
        - Delete current box ("Delete")
        - Move to previous (left arrow) / next (right arrow) image
    3. Edit mode ({HOTKEY_EDIT})
        - Select previous (left arrow) / next (right arrow) box
        - Resize edges or move box using mouse
        - Delete selected box ("Delete")
    4. Other commands:
        - Toggle show/hide labels ({HOTKEY_HIDE})
        - Exit annotator (esc)
        """)
    
    
    filenames = list(os.listdir(input_images_dir))
    filename_idx = 0

    prev_boxes = []
    
    while 0 <= filename_idx < len(filenames):
        filename = filenames[filename_idx]
        image_path = os.path.join(input_images_dir, filename)
        label_path = os.path.join(output_labels_dir, f"{'.'.join(filename.split('.')[:-1])}.txt")

        # Read image
        image = cv2.imread(image_path)
        image_height, image_width, _ = image.shape
        image_size = (image_height, image_width)
        
        if image is None:
            if DEBUG:
                print(f"[Warning] Image not found: {filename}")
            continue
        
        # Get saved boxes
        saved_boxes = _get_annotation(label_path, image_size)

        if Features.PREV_DUPLICATE in FEATURES:
            if not os.path.exists(label_path):
                saved_boxes = prev_boxes.copy()
        
        # Annotating
        boxes = _annotate_image(image, saved_boxes, f"{filename} (Image count: {filename_idx+1}/{len(filenames)})")
        
        if Features.PREV_DUPLICATE in FEATURES:
            prev_boxes = boxes.copy()

        # Convert to label text
        label_text = _generate_label(boxes, image_size)

        # Save labels (annotations)
        if save_data:
            with open(label_path, "w") as f:
                f.writelines(label_text)
        
        # Check for commands
        if is_exit:
            is_exit = False
            break
        elif is_next:
            filename_idx += 1
            is_next = False
        elif is_prev:
            filename_idx -= 1
            is_prev = False
            
    cv2.destroyAllWindows()



if __name__ == "__main__":
    # TODO: Handle pass arguments later
    INPUT_IMAGES_DIR = os.path.join(DATA_SILVER_YOUTUBE_FRAMES_DIR, "UvdI37dQFUI_1_1")
    OUTPUT_LABELS_DIR = os.path.join(DATA_SILVER_YOUTUBE_ANNOTATIONS_DIR, "UvdI37dQFUI_1_1")
    
    run_annotator(
        input_images_dir=INPUT_IMAGES_DIR,
        output_labels_dir=OUTPUT_LABELS_DIR,
        save_data=PRODUCTION_ENV,
    )
