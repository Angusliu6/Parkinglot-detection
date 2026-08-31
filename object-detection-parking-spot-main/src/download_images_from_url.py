import os
import requests
import uuid
from pathlib import Path

def download_image_from_url(url, save_dir):
    """
    从URL下载图片并保存到本地目录
    :param url: 图片URL
    :param save_dir: 保存目录
    :return: 保存后的本地文件路径
    """
    try:
        # 确保保存目录存在
        os.makedirs(save_dir, exist_ok=True)

        # 生成唯一文件名
        file_extension = url.split('.')[-1].split('?')[0].lower()  # 获取文件扩展名
        if file_extension not in ['jpg', 'jpeg', 'png', 'bmp', 'gif']:
            file_extension = 'jpg'  # 默认使用jpg格式
        file_name = f"{uuid.uuid4()}.{file_extension}"
        save_path = os.path.join(save_dir, file_name)

        # 下载图片
        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status()  # 如果请求失败，抛出异常

        # 保存图片
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        print(f"图片已成功下载到: {save_path}")
        return save_path
    except Exception as e:
        print(f"下载图片失败: {e}")
        return None


def update_camera_mapping(url_mapping, save_base_dir):
    """
    更新CAMERA_MAPPING，将URL替换为本地文件路径
    :param url_mapping: 包含区域ID和URL列表的字典
    :param save_base_dir: 保存图片的基础目录
    :return: 更新后的CAMERA_MAPPING字典
    """
    updated_mapping = {}

    for region_id, url_list in url_mapping.items():
        local_paths = []
        region_dir = os.path.join(save_base_dir, region_id)

        for url in url_list:
            local_path = download_image_from_url(url, region_dir)
            if local_path:
                local_paths.append(local_path)

        if local_paths:
            updated_mapping[region_id] = local_paths
        else:
            print(f"警告: 区域 {region_id} 没有成功下载任何图片")

    return updated_mapping


if __name__ == "__main__":
    # 示例用法
    # 1. 定义包含区域ID和URL列表的字典
    url_mapping = {
        "A": [
            "http://example.com/camera1.jpg",
            "http://example.com/camera2.jpg",
            # 添加更多URL...
        ],
        "B": [
            "http://example.com/camera3.jpg",
            # 添加更多URL...
        ]
    }

    # 2. 定义保存图片的基础目录
    save_base_dir = r"C:\Users\18622\Desktop\停车位测试素材\images\from_url"

    # 3. 更新CAMERA_MAPPING
    updated_camera_mapping = update_camera_mapping(url_mapping, save_base_dir)

    # 4. 打印更新后的CAMERA_MAPPING，方便复制到api.py中
    print("\n更新后的CAMERA_MAPPING:")
    print("CAMERA_MAPPING = {")
    for region_id, paths in updated_camera_mapping.items():
        print(f"    \"{region_id}\": [")
        for path in paths:
            print(f"        r\"{path}\",")
        print("    ],")
    print("}")