import os
import sys
import requests
from fastapi import HTTPException
import numpy as np
import cv2
from PIL import Image as PILImage
import io

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 从api.py导入必要的函数和类
from src.api import predict_stitch_parking_spots, Image, MultiImageMatches, PairMatch, build_homographies, find_connected_components, set_gain_compensations, simple_blending, run_prediction

# 测试用的CAMERA_MAPPING，包含URL
TEST_CAMERA_MAPPING = {
    "TEST_URL": [
        # 替换为实际可访问的图片URL
        "https://via.placeholder.com/300x200.jpg",
        "https://via.placeholder.com/300x200.jpg"
    ],
    "TEST_MIXED": [
        # 混合URL和本地路径
        "https://via.placeholder.com/300x200.jpg",
        r"C:\Users\18622\Desktop\停车位测试素材\images\微信图片_20250724111022_174.jpg"
    ]
}

# 重写api.py中的CAMERA_MAPPING
import src.api
src.api.CAMERA_MAPPING = {**src.api.CAMERA_MAPPING, **TEST_CAMERA_MAPPING}

async def test_url_images():
    print("开始测试从URL读取图片...")

    # 测试纯URL的情况
    print("\n测试1: 纯URL图片")
    try:
        result = await predict_stitch_parking_spots("TEST_URL")
        print("测试1成功!")
        print(f"结果: {result}")
    except Exception as e:
        print(f"测试1失败: {str(e)}")

    # 测试混合URL和本地路径的情况
    print("\n测试2: 混合URL和本地路径")
    try:
        result = await predict_stitch_parking_spots("TEST_MIXED")
        print("测试2成功!")
        print(f"结果: {result}")
    except Exception as e:
        print(f"测试2失败: {str(e)}")

    # 测试无效URL的情况
    print("\n测试3: 无效URL")
    try:
        # 添加一个无效的URL
        src.api.CAMERA_MAPPING["INVALID_URL"] = ["https://invalid-url-123456789.jpg"]
        result = await predict_stitch_parking_spots("INVALID_URL")
        print("测试3失败: 应该抛出异常但没有")
    except HTTPException as e:
        print(f"测试3成功: 正确抛出异常 - {str(e)}")
    except Exception as e:
        print(f"测试3失败: 抛出了意外的异常 - {str(e)}")

if __name__ == "__main__":
    # 运行测试
    import asyncio
    asyncio.run(test_url_images())
    print("\n测试完成")