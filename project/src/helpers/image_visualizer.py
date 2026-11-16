import os
import cv2

from config import (
    DEBUG,
    DATA_GOLD_DATASET_1
)

from .utils import (
    BoxType,
    _get_annotations, _cv2_draw_box,
)


# Image visualizer config
HOTKEY_HIDE = "h"
HOTKEY_RELOAD = "r"

IN_BOX_PADDING = 1


# Constants
CV2_WINDOW_NAME = "Image Visualizer"


# Variables
is_label_hidden = False
mouse_position = (0, 0)



def _cv2_mouse_callback(event, x, y, flags, param):
    global mouse_position
    mouse_position = (x, y)

def _cv2_setup():
    cv2.namedWindow(CV2_WINDOW_NAME)
    cv2.setMouseCallback(CV2_WINDOW_NAME, _cv2_mouse_callback)


def _is_in_box(box: BoxType, pos: tuple[int, int]) -> bool:
    _, x1, y1, x2, y2 = box
    xcur, ycur = pos
    return (
        (x1 + IN_BOX_PADDING <= xcur <= x2 - IN_BOX_PADDING) 
        and (y1 + IN_BOX_PADDING <= ycur <= y2 - IN_BOX_PADDING) 
    )



def run_image_visualizer(image_path: str, label_path: str):
    global is_label_hidden, mouse_position
    
    if not os.path.exists(image_path):
        if DEBUG:
            print(f"[Error] Missing image path: {image_path}")
        return
    
    if not os.path.exists(label_path):
        if DEBUG:
            print(f"[Error] Missing label path: {label_path}")
        return

    if DEBUG:
        print(f"""
[INFO] Image Visualizer guide
+ Press "{HOTKEY_HIDE}" to toggle show/hide labels
+ Press "{HOTKEY_RELOAD}" to reload image
+ Hovering mouse on box to highlight and show label (press "{HOTKEY_RELOAD}" to reload mouse position when hovered)
+ Press "Esc" to exit the visualizer
        """)
    
    _cv2_setup()
    
    image = cv2.imread(image_path)
    image_height, image_width, _ = image.shape
    
    boxes = _get_annotations(label_path, image_size=(image_height, image_width))
    
    while True:
        display = image.copy()

        for box in boxes:
            # If mouse hover inside the box, show the label and highlight the box
            if _is_in_box(box, mouse_position):
                _cv2_draw_box(display, box, is_label_hidden=False, is_selected=True)
            else:
                _cv2_draw_box(display, box, is_label_hidden)
        
        cv2.imshow(CV2_WINDOW_NAME, display)
        
        key = cv2.waitKey(0) & 0xFF
        
        if key == ord(HOTKEY_HIDE):
            is_label_hidden = not is_label_hidden
        elif key == ord(HOTKEY_RELOAD):
            continue
        elif key == 27: # esc
            break
    
    cv2.destroyAllWindows()



if __name__ == "__main__":
    # TODO: Hardcode link to test, pass arg later
    IMAGE_PATH = os.path.join(DATA_GOLD_DATASET_1, "images", "train", "0b73eb84-Untitled-142_jpg.rf.a5899f4b9e3d13b64e2243dc931e9b7a.jpg")
    LABEL_PATH = os.path.join(DATA_GOLD_DATASET_1, "labels", "train", "0b73eb84-Untitled-142_jpg.rf.a5899f4b9e3d13b64e2243dc931e9b7a.txt")

    run_image_visualizer(
        image_path=IMAGE_PATH, 
        label_path=LABEL_PATH,
    )

