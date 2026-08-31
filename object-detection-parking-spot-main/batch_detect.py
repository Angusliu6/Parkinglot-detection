import os
import glob
import argparse
from ultralytics import YOLO

def parse_args():
    parser = argparse.ArgumentParser(description='YOLOv8 Parking Spot Detection')
    parser.add_argument('--input-folder', type=str,
                        default='C:\\Users\\18622\\Desktop\\停车位测试素材',
                        help='输入图片文件夹路径')
    parser.add_argument('--model-path', type=str,
                        default='../configs/yolov8_pklot.pt',
                        help='训练好的模型路径')
    parser.add_argument('--output-folder', type=str,
                        default='results\\parking_detection_results',
                        help='检测结果输出路径')
    parser.add_argument('--conf-thres', type=float, default=0.25,
                        help='检测置信度阈值（0-1）')
    parser.add_argument('--imgsz', type=int, default=640,
                        help='模型输入尺寸（需与训练尺寸一致）')
    return parser.parse_args()

def main():
    args = parse_args()
    
    # 调试输出参数信息
    print(f"[DEBUG] 加载模型路径: {os.path.abspath(args.model_path)}")
    print(f"[DEBUG] 输入文件夹: {os.path.abspath(args.input_folder)}")
    print(f"[DEBUG] 输出文件夹: {os.path.abspath(args.output_folder)}")
    
    # 创建输出目录
    os.makedirs(args.output_folder, exist_ok=True)
    
    # 加载模型
    try:
        model = YOLO(args.model_path)
        print("[DEBUG] 模型加载成功")
    except Exception as e:
        print(f"[ERROR] 模型加载失败: {str(e)}")
        return
    
    # 获取图片列表
    image_extensions = ['*.jpg', '*.jpeg', '*.png']
    image_paths = []
    for ext in image_extensions:
        full_pattern = os.path.join(args.input_folder, ext)
        found = glob.glob(full_pattern)
        print(f"[DEBUG] 搜索模式: {full_pattern} 找到 {len(found)} 张图片")
        image_paths.extend(found)
    
    if not image_paths:
        print("[WARNING] 未找到任何图片文件")
        return
    
    print(f"准备处理 {len(image_paths)} 张图片...")
    
    # 处理每张图片
    for idx, img_path in enumerate(image_paths, 1):
        print(f"\n处理进度: {idx}/{len(image_paths)}")
        print(f"当前文件: {os.path.basename(img_path)}")
        
        try:
            # 执行检测
            results = model.predict(
                source=img_path,
                conf=args.conf_thres,
                imgsz=args.imgsz,
                save=True,
                project=args.output_folder,
                name='',
                exist_ok=True,
                show=True,
                device='cpu'
            )
            
            # 输出检测结果
            if results and results[0].boxes:
                print(f"检测到 {len(results[0].boxes)} 个停车位")
                for i, box in enumerate(results[0].boxes):
                    print(f"停车位 {i+1}: 置信度 {box.conf.item():.2f}, 坐标 {box.xywhn.tolist()}")
            else:
                print("未检测到目标")
                
        except Exception as e:
            print(f"处理 {img_path} 时出错: {str(e)}")
    
    print(f"\n处理完成，结果保存在: {os.path.abspath(args.output_folder)}")

if __name__ == '__main__':
    main()