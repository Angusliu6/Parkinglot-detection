import os
import cv2
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from ultralytics import YOLO
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

# Paths
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WORKSPACE_ROOT = os.path.abspath(os.path.join(PROJECT_ROOT, ".."))
MODEL_WEIGHTS_PATH = os.getenv(
    "PARKING_OBB_MODEL_PATH",
    os.path.join(WORKSPACE_ROOT, "yolo11x-obb_pklot0913.pt"),
)
TEST_IMAGES_PATH = os.getenv(
    "PARKING_TEST_IMAGES",
    os.path.join(PROJECT_ROOT, "data", "preprocessed", "test", "images"),
)
RESULTS_DIR = os.getenv("PARKING_RESULTS_DIR", os.path.join(PROJECT_ROOT, "pred"))

# Ensure results directory exists
os.makedirs(RESULTS_DIR, exist_ok=True)

def plot_predictions(image, obb_boxes, labels, title, save_path):
    """
    Plots the image with predicted OBB (oriented bounding boxes) and saves it as a PNG.
    """
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))

    for box, label in zip(obb_boxes, labels):
        # OBB box format: [x1,y1,x2,y2,x3,y3,x4,y4] (four corners)
        color = 'red' if label == 1 else 'blue'  # Red for occupied, blue for empty
        # Convert to list of tuples for Polygon
        polygon = [(box[i], box[i+1]) for i in range(0, len(box), 2)]
        ax.add_patch(patches.Polygon(polygon, fill=False, edgecolor=color, linewidth=2))
        # Add label at top-left corner
        ax.text(polygon[0][0], polygon[0][1] - 5, f"{'Occupied' if label == 1 else 'Empty'}",
                color=color, fontsize=10, weight='bold')

    ax.set_title(title)
    ax.axis('off')
    plt.savefig(save_path, bbox_inches='tight')
    plt.close(fig)  # Explicitly close figure to prevent memory leak
    print(f"Saved: {save_path}")

def infer_and_visualize_all_images():
    """
    Loads the YOLO model, iterates through all images in TEST_IMAGES_PATH,
    and plots OBB predictions.
    """
    print("Loading the YOLO model...")
    model = YOLO(MODEL_WEIGHTS_PATH)

    # Get all images from the test folder
    test_images = [f for f in os.listdir(TEST_IMAGES_PATH)
                   if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp'))]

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
        try:
            results = model(image_path, conf=0.413, imgsz=640)
            # Check if OBB results exist
            if results and results[0].obb and results[0].obb.xyxyxyxy is not None:
                # Get OBB boxes (xyxyxyxy format: 8 values for 4 corners)
                obb_boxes = results[0].obb.xyxyxyxy.cpu().numpy()
                prediction_classes = results[0].obb.cls.cpu().numpy()
                prediction_labels = [int(cls) for cls in prediction_classes]
            else:
                print(f"No OBB detections for {image_file}. Skipping visualization.")
                continue

            # Plot and save predictions
            plot_predictions(image, obb_boxes, prediction_labels,
                            f"Predicted OBB Detection - {image_file}",
                            os.path.join(RESULTS_DIR, f"predicted_{image_file}"))
        except Exception as e:
            print(f"Error processing {image_file}: {e}")
            continue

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
