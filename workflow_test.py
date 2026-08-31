import cv2
import requests
import time
import datetime
import os
import csv
import psutil
import argparse

# 定义API端点
# API_URL = "http://127.0.0.1:8002/predict/json"

def process_video(video_path, api_url, output_dir):
    # 确保输出目录存在
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 打开视频文件
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Cannot open video file {video_path}")
        return

    # 获取视频的帧率
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_interval = int(fps * 5)  # 每5秒一帧
    frame_count = 0

    # 准备CSV文件以保存性能和资源使用情况报告
    api_performance_report_path = os.path.join(output_dir, 'api_performance_report.csv')
    resource_usage_report_path = os.path.join(output_dir, 'resource_usage_report.csv')

    with open(api_performance_report_path, 'w', newline='') as api_file, \
         open(resource_usage_report_path, 'w', newline='') as resource_file:
        
        api_writer = csv.writer(api_file)
        resource_writer = csv.writer(resource_file)
        
        # 写入CSV文件头
        api_writer.writerow(['timestamp', 'frame_number', 'response_time_ms', 'total_spots', 'occupied_spots', 'empty_spots', 'status_code'])
        resource_writer.writerow(['timestamp', 'cpu_usage_percent', 'memory_usage_mb'])

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # 每隔5秒处理一帧
            if frame_count % frame_interval == 0:
                try:
                    # 记录资源使用情况
                    timestamp = datetime.datetime.now().isoformat()
                    cpu_usage = psutil.cpu_percent(interval=None)
                    memory_info = psutil.virtual_memory()
                    memory_usage_mb = memory_info.used / (1024 * 1024)
                    resource_writer.writerow([timestamp, cpu_usage, memory_usage_mb])

                    # 将帧编码为JPG格式
                    _, img_encoded = cv2.imencode('.jpg', frame)
                    
                    # 准备发送到API的文件
                    files = {'file': ('frame.jpg', img_encoded.tobytes(), 'image/jpeg')}
                    
                    # 发送请求并计时
                    start_time = time.time()
                    response = requests.post(api_url, files=files)
                    end_time = time.time()
                    
                    response_time_ms = (end_time - start_time) * 1000
                    response.raise_for_status()  # 如果请求失败则引发异常

                    # 解析JSON响应
                    result = response.json()
                    summary = result.get('summary', {})
                    total_spots = summary.get('total_spots', 0)
                    occupied_spots = summary.get('total_occupied', 0)
                    empty_spots = summary.get('total_empty', 0)
                    
                    # 保存原始帧和带标注的帧（可选）
                    frame_filename = os.path.join(output_dir, f'frame_{frame_count // frame_interval:04d}.jpg')
                    cv2.imwrite(frame_filename, frame)

                    # 将性能数据写入CSV
                    api_writer.writerow([timestamp, frame_count, response_time_ms, total_spots, occupied_spots, empty_spots, response.status_code])
                    
                    print(f"Frame {frame_count}: Response time: {response_time_ms:.2f} ms, Occupied: {occupied_spots}, Empty: {empty_spots}")

                except requests.exceptions.RequestException as e:
                    print(f"Frame {frame_count}: API request failed: {e}")
                    error_frame_filename = os.path.join(output_dir, f'dify_error_frame_{frame_count // frame_interval:04d}.txt')
                    with open(error_frame_filename, 'w') as f:
                        f.write(str(e))

            frame_count += 1

    cap.release()
    print("Video processing finished.")
    print(f"API performance report saved to: {api_performance_report_path}")
    print(f"Resource usage report saved to: {resource_usage_report_path}")

if __name__ == '__main__':
    # 设置命令行参数解析
    parser = argparse.ArgumentParser(description='Test parking detection API with a video.')
    parser.add_argument('--video', type=str, required=True, help='Path to the video file.')
    parser.add_argument('--api_url', type=str, required=True, help='URL of the prediction API.')
    parser.add_argument('--output_dir', type=str, default='workflow_test_results', help='Directory to save results.')
    
    args = parser.parse_args()
    
    # 运行视频处理
    process_video(args.video, args.api_url, args.output_dir)