import os
from ultralytics import YOLO

from config import (
    RANDOM_SEED, 
    MODELS_DIR, RESULTS_DIR,
    DATA_GOLD_DATASET_1,
)


def run_experiment():
    EXP_NAME = "e001_roboflow_yolo"
    RUN_NAME = "dataset_1-yolov8n"
    
    # Train model
    model_path = os.path.join(MODELS_DIR, "yolov8n.pt")
    model = YOLO(model_path)

    train_results = model.train(
        data=os.path.join(DATA_GOLD_DATASET_1, "data.yaml"),

        epochs=20,
        imgsz=640,
        batch=4,
        device="cpu",

        project=os.path.join(RESULTS_DIR, EXP_NAME, "runs"),
        name=RUN_NAME,

        pretrained=True,
        seed=RANDOM_SEED,
    )
    
    # Import model
    model = YOLO(os.path.join(RESULTS_DIR, EXP_NAME, "runs", RUN_NAME, "weights", "best.pt"))
    
    # Validate model
    metrics = model.val(
        data=os.path.join(DATA_GOLD_DATASET_1, "data.yaml"),
        split="val"
    )

    # Evaluate model
    model_path = os.path.join(RESULTS_DIR, EXP_NAME, "runs", RUN_NAME, "weights", "best.pt")
    model = YOLO(model_path)
    
    eval_results = model.predict(
        source=os.path.join(DATA_GOLD_DATASET_1, "images", "test"),
        imgsz=640,
        conf=0.3,
        save=True,
        project=os.path.join(RESULTS_DIR, EXP_NAME, "runs", RUN_NAME),
        name="predictions",
    )
    
    

if __name__ == "__main__":
    run_experiment()
