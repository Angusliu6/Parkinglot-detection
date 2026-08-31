import pandas as pd
import matplotlib.pyplot as plt
import os

def visualize_performance(log_dir):
    api_report_path = os.path.join(log_dir, 'api_performance_report.csv')
    resource_report_path = os.path.join(log_dir, 'resource_usage_report.csv')

    if not os.path.exists(api_report_path) or not os.path.exists(resource_report_path):
        print("Report files not found.")
        return

    # 读取数据
    api_df = pd.read_csv(api_report_path)
    resource_df = pd.read_csv(resource_report_path)

    # 转换时间戳为datetime对象
    api_df['timestamp'] = pd.to_datetime(api_df['timestamp'])
    resource_df['timestamp'] = pd.to_datetime(resource_df['timestamp'])

    # 创建图表
    fig, axs = plt.subplots(3, 1, figsize=(12, 18))

    # API响应时间
    axs[0].plot(api_df['timestamp'], api_df['response_time_ms'], marker='o', linestyle='-')
    axs[0].set_title('API Response Time Over Time')
    axs[0].set_xlabel('Time')
    axs[0].set_ylabel('Response Time (ms)')
    axs[0].grid(True)

    # CPU使用率
    axs[1].plot(resource_df['timestamp'], resource_df['cpu_usage_percent'], marker='o', linestyle='-', color='r')
    axs[1].set_title('CPU Usage Over Time')
    axs[1].set_xlabel('Time')
    axs[1].set_ylabel('CPU Usage (%)')
    axs[1].grid(True)

    # 内存使用量
    axs[2].plot(resource_df['timestamp'], resource_df['memory_usage_mb'], marker='o', linestyle='-', color='g')
    axs[2].set_title('Memory Usage Over Time')
    axs[2].set_xlabel('Time')
    axs[2].set_ylabel('Memory Usage (MB)')
    axs[2].grid(True)

    plt.tight_layout()
    
    # 保存图表
    output_path = os.path.join(log_dir, 'performance_visualization.png')
    plt.savefig(output_path)
    print(f"Visualization saved to {output_path}")

if __name__ == '__main__':
    visualize_performance('workflow_test_results')