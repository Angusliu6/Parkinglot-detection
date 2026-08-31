import cv2
import os

image_path = r'C:\Users\18622\Desktop\停车位测试素材\images\微信图片_20250724111022_174.jpg'

# 检查文件是否存在
if not os.path.exists(image_path):
    print(f'File does not exist: {image_path}')
else:
    # 尝试用OpenCV读取图片
    img = cv2.imread(image_path)
    if img is not None:
        print(f'Image loaded successfully. Shape: {img.shape}')
    else:
        print('Failed to load image with OpenCV.')