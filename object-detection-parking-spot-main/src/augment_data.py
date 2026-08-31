import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import cv2
import numpy as np
import albumentations as A
from tqdm import tqdm
from collections import defaultdict



# --- 1. 配置区域 ---
# 输入目录 (请根据您的项目结构修改)
SOURCE_DIR = r"C:\Users\18622\Desktop\My First Project.v5i.yolov8-obb\train"
IMAGES_DIR = os.path.join(SOURCE_DIR, 'images')
LABELS_DIR = os.path.join(SOURCE_DIR, 'labels')

# 输出目录 (增强后的数据将保存在这里)
OUTPUT_DIR = r"C:\Users\18622\Desktop\After2"
AUG_IMAGES_DIR = os.path.join(OUTPUT_DIR, 'images')
AUG_LABELS_DIR = os.path.join(OUTPUT_DIR, 'labels')

# 每张原始图片生成多少张增强图片
AUGMENTATIONS_PER_IMAGE = 12

# --- 2. 定义增强流程 ---
# 创建一个强大的、多样化的增强管道 (Pipeline)
# BboxParams 在这里被 KeypointParams 替代，以处理定向边界框
transform = A.Compose([
    # --- 几何变换 ---
    # 随机裁剪并缩放，模拟不同距离和视角
    A.RandomResizedCrop(size=(640, 640), scale=(0.6, 1.0), ratio=(0.75, 1.33), p=0.8),
    # 水平翻转
    A.HorizontalFlip(p=0.5),
    # 随机旋转、缩放和剪切（仿射变换），对于倾斜的停车位视角非常重要
    A.Affine(scale=(0.85, 1.15), shear=(-10, 10), rotate=(-20, 20), p=0.7, border_mode=cv2.BORDER_CONSTANT),
    # 90度旋转，增加角度多样性
    A.RandomRotate90(p=0.5),

    # --- 色彩和质量变换 ---
    # 调整亮度、对比度、饱和度和色调，模拟不同光照和天气
    # 参数调整得更温和，以贴合老旧小区通常光线不佳但变化不会过于剧烈的特点
    A.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.15, hue=0.08, p=0.8),
    # 模拟曝光变化
    A.RandomGamma(gamma_limit=(80, 120), p=0.5),
    # 添加高斯噪声，模拟传感器噪声
    A.GaussNoise(p=0.3),
    # 高斯模糊，模拟失焦
    A.GaussianBlur(blur_limit=(3, 5), p=0.4),

], keypoint_params=A.KeypointParams(
    format='xy',              # 坐标格式是 (x, y)
    label_fields=['keypoint_class_labels', 'keypoint_object_indices'], # 关联标签
    remove_invisible=True,    # 自动移除变换后超出图像边界的关键点
    # check_validity 在新版本中已集成或移除，此处不再需要
))


# --- 3. 主处理函数 ---
def augment_data():
    """
    主函数，用于读取数据、执行增强并保存结果。
    """
    print("--- 开始数据增强 ---")

    # 创建输出目录
    os.makedirs(AUG_IMAGES_DIR, exist_ok=True)
    os.makedirs(AUG_LABELS_DIR, exist_ok=True)

    image_files = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

    # 使用 tqdm 创建进度条
    for image_name in tqdm(image_files, desc="处理图片中"):
        image_path = os.path.join(IMAGES_DIR, image_name)
        
        # 构建对应的标签文件路径
        base_name = os.path.splitext(image_name)[0]
        label_path = os.path.join(LABELS_DIR, f"{base_name}.txt")

        # 读取图片和标签
        image = cv2.imread(image_path)
        if image is None:
            print(f"警告：无法读取图片 {image_path}，已跳过。")
            continue
            
        # Albumentations 需要 RGB 格式
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        height, width, _ = image.shape

        if not os.path.exists(label_path):
            print(f"警告：图片 {image_name} 没有对应的标签文件，已跳过。")
            continue

        # 为 Albumentations 准备数据
        keypoints = []
        keypoint_class_labels = []
        keypoint_object_indices = []
        
        with open(label_path, 'r') as f:
            lines = f.readlines()

        for object_index, line in enumerate(lines):
            parts = line.strip().split()
            class_id = int(parts[0])
            coords = np.array([float(c) for c in parts[1:]]).reshape(-1, 2)
            
            # 将归一化坐标转换为绝对像素坐标
            pixel_coords = coords * np.array([width, height])
            
            for (x, y) in pixel_coords:
                keypoints.append((x, y))
                keypoint_class_labels.append(class_id)
                # 为每个关键点添加一个唯一的对象索引，以便后续重组
                keypoint_object_indices.append(object_index)

        # 为每张图片执行N次增强
        for i in range(AUGMENTATIONS_PER_IMAGE):
            try:
                # 应用增强变换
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

                # 检查是否有任何有效的关键点被保留下来
                if not aug_keypoints:
                    continue

                # --- 重组和验证增强后的标签 ---
                # 使用字典将属于同一原始对象（通过索引识别）的关键点分组
                objects = defaultdict(list)
                for kp, label, index in zip(aug_keypoints, aug_labels, aug_indices):
                    objects[index].append({'kp': kp, 'label': label})
                
                new_label_lines = []
                aug_height, aug_width, _ = aug_image.shape

                for obj_idx, kps_info in objects.items():
                    # 只有当一个对象的所有4个角点都保留下来时，才认为它是有效的
                    if len(kps_info) == 4:
                        class_label = int(kps_info[0]['label'])
                        
                        # 获取所有角点坐标并归一化
                        new_coords_flat = []
                        for kp_info in kps_info:
                            x, y = kp_info['kp']
                            norm_x = x / aug_width
                            norm_y = y / aug_height
                            # 确保坐标在 [0, 1] 范围内
                            norm_x = np.clip(norm_x, 0.0, 1.0)
                            norm_y = np.clip(norm_y, 0.0, 1.0)
                            new_coords_flat.extend([norm_x, norm_y])

                        # 格式化为YOLO OBB格式的字符串
                        coords_str = " ".join([f"{c:.6f}" for c in new_coords_flat])
                        new_label_lines.append(f"{class_label} {coords_str}")
                
                # 如果增强后图像中还有有效的标注，则保存
                if new_label_lines:
                    # 生成新的文件名
                    new_base_name = f"{base_name}_aug_{i}"
                    new_image_path = os.path.join(AUG_IMAGES_DIR, f"{new_base_name}.jpg")
                    new_label_path = os.path.join(AUG_LABELS_DIR, f"{new_base_name}.txt")

                    # 保存增强后的图片 (转回 BGR 以便 OpenCV 保存)
                    cv2.imwrite(new_image_path, cv2.cvtColor(aug_image, cv2.COLOR_RGB2BGR))
                    
                    # 保存增强后的标签文件
                    with open(new_label_path, 'w') as f:
                        f.write("\n".join(new_label_lines))
            
            except Exception as e:
                print(f"错误：在处理 {image_name} 的增强时发生错误: {e}")


if __name__ == '__main__':
    # 在运行前，确保已安装所需库
    # pip install opencv-python-headless albumentations tqdm
    augment_data()
    print("--- 数据增强完成！ ---")
    print(f"增强后的数据已保存到 '{OUTPUT_DIR}' 文件夹中。")