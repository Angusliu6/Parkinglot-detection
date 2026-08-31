import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import cv2
import numpy as np
import albumentations as A
from tqdm import tqdm
from collections import defaultdict

# --- 1. Configuration ---
SOURCE_DIR = r"C:\Users\18622\Desktop\train_all_by_myself\5\train"
IMAGES_DIR = os.path.join(SOURCE_DIR, 'images')
LABELS_DIR = os.path.join(SOURCE_DIR, 'labels')

OUTPUT_DIR = r"C:\Users\18622\Desktop\trainallbymyself(output)\5"
AUG_IMAGES_DIR = os.path.join(OUTPUT_DIR, 'images')
AUG_LABELS_DIR = os.path.join(OUTPUT_DIR, 'labels')

AUGMENTATIONS_PER_IMAGE = 3

# --- 2. Define Augmentation Pipeline ---
transform = A.Compose([
    A.RandomResizedCrop(size=(640, 640), scale=(0.5, 1.0), ratio=(0.75, 1.33), p=0.7),
    A.HorizontalFlip(p=0.5),
    A.Rotate(limit=40, p=0.8, border_mode=cv2.BORDER_CONSTANT),
    A.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1, p=0.8),
    A.GaussNoise(var_limit=(10.0, 50.0), p=0.3),
    A.GaussianBlur(blur_limit=(3, 7), p=0.3),
], keypoint_params=A.KeypointParams(
    format='xy',
    label_fields=['keypoint_class_labels', 'keypoint_object_indices'],
    remove_invisible=True
))

# --- 3. Main Processing Function ---
def augment_data():
    print("--- Starting Data Augmentation ---")
    
    os.makedirs(AUG_IMAGES_DIR, exist_ok=True)
    os.makedirs(AUG_LABELS_DIR, exist_ok=True)
    
    image_files = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    for image_name in tqdm(image_files, desc="Processing Images"):
        image_path = os.path.join(IMAGES_DIR, image_name)
        base_name = os.path.splitext(image_name)[0]
        label_path = os.path.join(LABELS_DIR, f"{base_name}.txt")
        
        image = cv2.imread(image_path)
        if image is None:
            print(f"Warning: Unable to read image {image_path}, skipping.")
            continue
            
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        height, width, _ = image.shape
        
        if not os.path.exists(label_path):
            print(f"Warning: Image {image_name} has no corresponding label file, skipping.")
            continue
            
        keypoints = []
        keypoint_class_labels = []
        keypoint_object_indices = []
        
        with open(label_path, 'r') as f:
            lines = f.readlines()
            
        for object_index, line in enumerate(lines):
            parts = line.strip().split()
            class_id = int(parts[0])  # 0 for empty, 1 for occupied
            coords = np.array([float(c) for c in parts[1:]]).reshape(-1, 2)  # Assuming 4 points (8 values)
            
            pixel_coords = coords * np.array([width, height])
            
            for (x, y) in pixel_coords:
                keypoints.append((x, y))
                keypoint_class_labels.append(class_id)
                keypoint_object_indices.append(object_index)
        
        for i in range(AUGMENTATIONS_PER_IMAGE):
            try:
                transformed = transform(
                    image=image,
                    keypoints=keypoints,
                    keypoint_class_labels=keypoint_class_labels,
                    keypoint_object_indices=keypoint_object_indices
                )
                
                aug_image = transformed['image']
                aug_keypoints = transformed['keypoints']
                aug_labels = transformed['keypoint_class_labels']
                aug_indices = transformed['keypoint_object_indices']
                
                if not aug_keypoints:
                    continue
                    
                objects = defaultdict(list)
                for kp, label, index in zip(aug_keypoints, aug_labels, aug_indices):
                    objects[index].append({'kp': kp, 'label': label})
                    
                new_label_lines = []
                aug_height, aug_width, _ = aug_image.shape
                
                for obj_idx, kps_info in objects.items():
                    if len(kps_info) == 4:  # Ensure all 4 corners are present
                        class_label = int(kps_info[0]['label'])
                        
                        new_coords_flat = []
                        for kp_info in kps_info:
                            x, y = kp_info['kp']
                            norm_x = x / aug_width
                            norm_y = y / aug_height
                            norm_x = np.clip(norm_x, 0.0, 1.0)
                            norm_y = np.clip(norm_y, 0.0, 1.0)
                            new_coords_flat.extend([norm_x, norm_y])
                            
                        coords_str = " ".join([f"{c:.6f}" for c in new_coords_flat])
                        new_label_lines.append(f"{class_label} {coords_str}")
                
                if new_label_lines:
                    new_base_name = f"{base_name}_aug_{i}"
                    new_image_path = os.path.join(AUG_IMAGES_DIR, f"{new_base_name}.jpg")
                    new_label_path = os.path.join(AUG_LABELS_DIR, f"{new_base_name}.txt")
                    
                    cv2.imwrite(new_image_path, cv2.cvtColor(aug_image, cv2.COLOR_RGB2BGR))
                    
                    with open(new_label_path, 'w') as f:
                        f.write("\n".join(new_label_lines))
                        
            except Exception as e:
                print(f"Error: Failed to process augmentation for {image_name}: {e}")

if __name__ == '__main__':
    augment_data()
    print("--- Data Augmentation Completed! ---")
    print(f"Augmented data saved to '{OUTPUT_DIR}' folder.")