import os
import random
import numpy as np
import torch
from ultralytics import YOLO
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix, classification_report

# Set fixed seed for reproducibility
SEED = 42
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)
torch.cuda.manual_seed_all(SEED)

# Paths
DATA_CONFIG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data/preprocessed/data_finetune.yaml'))
CONFIGS_DIR = "configs"
RESULTS_DIR = "results"
MODEL_SAVE_PATH = os.path.join(CONFIGS_DIR, "yolov8_pklot_finetuned.pt")
EVALUATION_FILE = os.path.join(RESULTS_DIR, "evaluation_metrics_finetuned.txt")

# Ensure directories exist
os.makedirs(CONFIGS_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)

def train_model():
    """
    Fine-tunes a YOLOv8 model on a specific dataset.
    """
    print("Initializing YOLOv8 model for fine-tuning...")
    # Load the pre-trained model
    model = YOLO(os.path.join(CONFIGS_DIR, "yolov8_pklot.pt"))

    print("Starting fine-tuning...")
    # Fine-tune the model on the new dataset
    # Key parameters for effective fine-tuning:
    # 1. lr0: A low initial learning rate is crucial to avoid catastrophic forgetting.
    #    It ensures the model makes small adjustments rather than drastic changes.
    # 2. freeze: Freezing the initial layers of the network preserves general features
    #    (like edges, textures) learned from the large dataset. We only train the
    #    later layers to adapt to the specifics of the new dataset (e.g., parking spots without lines).
    #    '10' means freezing the first 10 layers. Adjust as needed.
    model.train(
        data=DATA_CONFIG_PATH,    # Path to the fine-tuning dataset configuration
        epochs=20,                # Reduced epochs for fine-tuning
        batch=128,                 # Adjust batch size based on your GPU memory
        imgsz=640,                # Image size
        workers=4,                # Number of workers
        seed=SEED,                # Set the seed
        project=CONFIGS_DIR,      # Save configs and logs in the configs directory
        name="yolov8_pklot_finetune", # Experiment name
        lr0=0.008,                # Use a small initial learning rate for fine-tuning
        freeze=10                 # Freeze the first 10 layers of the model
    )
    print("Training completed!")

    # Save the trained model
    model.save(MODEL_SAVE_PATH)
    print(f"Model saved to {MODEL_SAVE_PATH}")

    return model

def evaluate_model(model):
    """
    Evaluates the trained YOLOv8 model and computes metrics.
    """
    print("Evaluating the model on the test set...")
    # Perform validation and testing on the test set
    results = model.val()

    # Extract predictions and ground truths for metric calculation
    y_true, y_pred = [], []
    for batch in results.pred:
        for pred in batch:  # Each prediction
            class_id = pred[-1].item()
            y_pred.append(int(class_id))
        for gt in batch:  # Each ground truth
            class_id = gt[-1].item()
            y_true.append(int(class_id))

    # Compute evaluation metrics
    precision = precision_score(y_true, y_pred, average="binary", pos_label=1)
    recall = recall_score(y_true, y_pred, average="binary", pos_label=1)
    f1 = f1_score(y_true, y_pred, average="binary", pos_label=1)
    cm = confusion_matrix(y_true, y_pred)

    # Save metrics to a file
    with open(EVALUATION_FILE, "w") as f:
        f.write(f"Confusion Matrix:\n{cm}\n")
        f.write(f"Precision: {precision:.4f}\n")
        f.write(f"Recall: {recall:.4f}\n")
        f.write(f"F1 Score: {f1:.4f}\n")
        f.write("\nClassification Report:\n")
        f.write(classification_report(y_true, y_pred))

    print(f"Evaluation metrics saved to {EVALUATION_FILE}")

def main():
    """
    Main function to train and evaluate the YOLOv8 model.
    """
    try:
        # Step 1: Train the YOLOv8 model
        trained_model = train_model()

        # Step 2: Evaluate the trained model
        evaluate_model(trained_model)

        print("Model training and evaluation completed successfully!")
    except Exception as e:
        print(f"Error during training or evaluation: {e}")
        exit(1)

if __name__ == "__main__":
    main()