import cv2
import time
import os
import threading

# ----------------- 配置区 -----------------

# 定义视频源
# 键是你的区域ID (Region ID)，值是视频流地址或本地视频文件路径
# 例如，RTSP流地址: "rtsp://admin:password@192.168.1.108:554/cam/realmonitor?channel=1&subtype=0"
# 本地视频文件用于测试: "C:\\videos\\test_video_A.mp4"
VIDEO_SOURCES = {
    "A": r"C:\\Users\\18622\\Desktop\\停车位测试素材\\videos\\A区模拟视频.mp4",
    "B": r"C:\\Users\\18622\\Desktop\\停车位测试素材\\videos\\D区模拟视频.mp4",
    "服装界路南侧临时停车点": r"C:\\Users\\18622\\Desktop\\停车位测试素材\\videos\\D区模拟视频.mp4",
    "公司北侧": r"C:\\Users\\18622\\Desktop\\停车位测试素材\\videos\\公司北侧模拟视频.mp4",
    "公司南侧": r"C:\\Users\\18622\\Desktop\\停车位测试素材\\videos\\公司南侧模拟视频.mp4",
    "公司西侧": r"C:\\Users\\18622\\Desktop\\停车位测试素材\\videos\\公司西侧模拟视频.mp4",
    #"服装界路南侧临时停车点": "rtsp://your_camera_stream_url_here" 
}

# 定义抽取的帧图片要保存到的目录
# 最好是一个专门的目录，方便管理
OUTPUT_IMAGE_DIR = r"C:\Users\18622\Desktop\parking_api\latest_frames"

# 抽帧频率（秒）
# 例如，2代表每2秒抽取一帧
FRAME_EXTRACTION_INTERVAL = 3  

# ----------------- 代码实现 -----------------

def extract_frame_from_stream(region_id, video_source, output_dir):
    """
    一个函数，用于处理单个视频流的抽帧任务。
    可以被线程调用，实现多路视频并行处理。
    """
    print(f"[{region_id}] 抽帧线程启动，来源: {video_source}")
    
    # 确保PIL库已导入
    try:
        from PIL import Image
        import numpy as np
        pil_available = True
    except ImportError:
        print(f"[{region_id}] 警告: 无法导入PIL库，备用保存方法不可用。")
        pil_available = False
    
    while True:
        cap = cv2.VideoCapture(video_source)
        
        if not cap.isOpened():
            print(f"[{region_id}] 错误: 无法打开视频源。将在10秒后重试...")
            time.sleep(10)
            continue

        try:
            ret, frame = cap.read()
            if ret:
                # 确保输出目录存在
                if not os.path.exists(output_dir):
                    try:
                        os.makedirs(output_dir, exist_ok=True)
                        print(f"[{region_id}] 已创建输出目录: {output_dir}")
                    except Exception as e_dir:
                        print(f"[{region_id}] 错误: 无法创建输出目录: {e_dir}")
                        time.sleep(FRAME_EXTRACTION_INTERVAL)
                        continue
                     
                # 构建输出图片的文件名，确保中文路径正确处理
                # 使用区域ID的安全版本（移除或替换可能导致问题的字符）
                region_id_safe = ''.join(c for c in region_id if c.isalnum() or c in '._-')
                region_id_safe = region_id_safe.replace(' ', '_')  # 替换空格为下划线
                output_path = os.path.join(output_dir, f"{region_id_safe}.jpg")
                
                # 确保路径是绝对路径
                output_path = os.path.abspath(output_path)
                print(f"[{region_id}] 尝试保存帧到: {output_path}")
                
                # 保存图片，如果文件已存在则覆盖
                success = cv2.imwrite(output_path, frame)
                if success:
                    print(f"[{region_id}] 成功抽取并保存帧到: {output_path}")
                else:
                    print(f"[{region_id}] 失败: 无法保存帧到 {output_path}")
                    # 尝试使用另一种方式保存
                    if pil_available:
                        try:
                            # 将OpenCV图像转换为PIL图像并保存
                            # 转换BGR到RGB
                            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                            pil_image = Image.fromarray(rgb_frame)
                            pil_image.save(output_path)
                            print(f"[{region_id}] 成功使用PIL保存帧到: {output_path}")
                        except Exception as e2:
                            print(f"[{region_id}] 使用PIL保存也失败: {e2}")
                    else:
                        print(f"[{region_id}] 警告: PIL库不可用，无法尝试备用保存方法。")
            else:
                print(f"[{region_id}] 警告: 无法从视频源读取帧。")

        except Exception as e:
            print(f"[{region_id}] 处理帧时发生错误: {e}")
        finally:
            cap.release() # 释放资源
        
        # 等待指定的时间间隔
        time.sleep(FRAME_EXTRACTION_INTERVAL)


if __name__ == "__main__":
    # 确保输出目录存在
    if not os.path.exists(OUTPUT_IMAGE_DIR):
        os.makedirs(OUTPUT_IMAGE_DIR)
        print(f"已创建输出目录: {OUTPUT_IMAGE_DIR}")

    # 为每个视频源创建一个独立的线程来处理
    threads = []
    for region_id, source_url in VIDEO_SOURCES.items():
        thread = threading.Thread(
            target=extract_frame_from_stream,
            args=(region_id, source_url, OUTPUT_IMAGE_DIR)
        )
        threads.append(thread)
        thread.start()

    print("所有视频抽帧线程已启动...")
    # 等待所有线程完成 (虽然在这个无限循环的例子中不会发生)
    for thread in threads:
        thread.join()