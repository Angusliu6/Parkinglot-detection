import os
import random
from ultralytics import YOLO
import cv2
import matplotlib.pyplot as plt
import matplotlib.patches as patches
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

# Paths
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WORKSPACE_ROOT = os.path.abspath(os.path.join(PROJECT_ROOT, ".."))
MODEL_WEIGHTS_PATH = os.getenv(
    "PARKING_MODEL_PATH",
    os.path.join(WORKSPACE_ROOT, "yolo11x-pkl0912-V1.pt"),
)
TEST_IMAGES_PATH = os.getenv(
    "PARKING_TEST_IMAGES",
    os.path.join(PROJECT_ROOT, "data", "preprocessed", "test", "images"),
)
RESULTS_DIR = os.getenv("PARKING_RESULTS_DIR", os.path.join(PROJECT_ROOT, "pred"))

# Ensure results directory exists
os.makedirs(RESULTS_DIR, exist_ok=True)

def plot_predictions(image, boxes, labels, title, save_path):
    """
    Plots the image with predicted bounding boxes (rectangular) and saves it as a PNG.
    """
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))

    for i, box in enumerate(boxes):
        x1, y1, x2, y2 = box
        label = labels[i]
        color = 'red' if label == 1 else 'blue'  # Red for occupied, blue for empty
        ax.add_patch(plt.Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, edgecolor=color, linewidth=2))
        ax.text(x1, y1 - 5, f"{'Occupied' if label == 1 else 'Empty'}", color=color, fontsize=10, weight='bold')

    ax.set_title(title)
    ax.axis('off')
    plt.savefig(save_path)
    plt.close()
    print(f"Saved: {save_path}")

def infer_and_visualize_all_images():
    """
    Loads the YOLO model, iterates through all images in TEST_IMAGES_PATH,
    and plots predictions.
    """
    # Load the YOLO model
    print("Loading the YOLO model...")
    model = YOLO(MODEL_WEIGHTS_PATH)

    # Get all images from the test folder
    test_images = [f for f in os.listdir(TEST_IMAGES_PATH) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp'))]

    if not test_images:
        print(f"No images found in {TEST_IMAGES_PATH}.")
        return

    print(f"Found {len(test_images)} images to process.")

    for idx, image_file in enumerate(test_images):
        image_path = os.path.join(TEST_IMAGES_PATH, image_file)

        print(f"Processing image {idx + 1}/{len(test_images)}: {image_file}")

        # Load the image
        image = cv2.imread(image_path)
        if image is None:
            print(f"Could not load image: {image_file}. Skipping.")
            continue

        # Run inference with the model
        results = model(image_path,conf=0.474)#yolo11x-pkl0912-V1
        #results = model(image_path,conf=0.413)#根据训练后得到的F1曲线，all classes” 的F1分数在置信度约为0.413时达到峰值0.93。这意味着如果将检测的置信度阈值设置为0.413，将获得最佳的综合性能
        predictions = results[0].boxes.xyxy.cpu().numpy()  # Get bounding boxes
        prediction_classes = results[0].boxes.cls.cpu().numpy()  # Get class IDs

        prediction_boxes = [(int(box[0]), int(box[1]), int(box[2]), int(box[3])) for box in predictions]
        prediction_labels = [int(cls) for cls in prediction_classes]

        # Plot and save predictions
        plot_predictions(image, prediction_boxes, prediction_labels,
                         f"Predicted Detection - {image_file}",
                         os.path.join(RESULTS_DIR, f"predicted_{image_file}"))

    print("Inference and visualization for all images completed.")

def main():
    """
    Main function to perform inference and save visualizations.
    """
    try:
        infer_and_visualize_all_images()
    except Exception as e:
        print(f"Error during inference: {e}")
        exit(1)

if __name__ == "__main__":
    main()
