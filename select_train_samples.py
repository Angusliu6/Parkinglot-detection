import os
import random
import shutil
import argparse
from pathlib import Path

def select_diverse_samples(images_dir, labels_dir, output_dir, num_samples=500):
    # 创建输出目录
    output_images = os.path.join(output_dir, 'images')
    output_labels = os.path.join(output_dir, 'labels')
    os.makedirs(output_images, exist_ok=True)
    os.makedirs(output_labels, exist_ok=True)

    # 获取所有图片文件
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
    image_files = []
    for file in os.listdir(images_dir):
        if any(file.lower().endswith(ext) for ext in image_extensions):
            image_files.append(file)

    # 检查文件数量
    total_images = len(image_files)
    print(f"找到 {total_images} 张图片")

    if total_images < num_samples:
        print(f"警告: 训练集只有 {total_images} 张图片，少于请求的 {num_samples} 张")
        num_samples = total_images

    # 随机选择样本（使用不同的种子确保每次运行结果不同）
    random.seed(42)  # 固定种子以确保可重复性，如有需要可以移除
    selected_images = random.sample(image_files, num_samples)

    # 复制选中的文件
    for img_file in selected_images:
        # 复制图片
        src_img = os.path.join(images_dir, img_file)
        dst_img = os.path.join(output_images, img_file)
        shutil.copy2(src_img, dst_img)

        # 复制对应的标签文件
        img_name = os.path.splitext(img_file)[0]
        label_file = f"{img_name}.txt"
        src_label = os.path.join(labels_dir, label_file)
        if os.path.exists(src_label):
            dst_label = os.path.join(output_labels, label_file)
            shutil.copy2(src_label, dst_label)
        else:
            print(f"警告: 未找到标签文件 {src_label}")

    print(f"已成功选择并复制 {len(selected_images)} 张图片和对应的标签到 {output_dir}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='从训练集中选择多样化的样本')
    parser.add_argument('--images_dir', type=str, \
                        default='C:\\Users\\18622\\Desktop\\TRAINALLBYMYSELF\\train\\images', \
                        help='图片目录路径')
    parser.add_argument('--labels_dir', type=str, \
                        default='C:\\Users\\18622\\Desktop\\TRAINALLBYMYSELF\\train\\labels', \
                        help='标签目录路径')
    parser.add_argument('--output_dir', type=str, \
                        default='C:\\Users\\18622\Desktop\\My First Project.v5i.yolov8-obb - copyversion\\trainfrom1', \
                        help='输出目录路径')
    parser.add_argument('--num_samples', type=int, default=500, help='选择的样本数量')

    args = parser.parse_args()

    # 检查输入目录是否存在
    if not os.path.exists(args.images_dir):
        print(f"错误: 图片目录不存在 {args.images_dir}")
        exit(1)
    if not os.path.exists(args.labels_dir):
        print(f"错误: 标签目录不存在 {args.labels_dir}")
        exit(1)

    # 执行选择
    select_diverse_samples(args.images_dir, args.labels_dir, args.output_dir, args.num_samples)