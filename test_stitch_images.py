import requests
import time

# API端点URL
# 注意：根据实际情况修改URL
base_url = "https://6c908f6a0ca6.ngrok-free.app"
endpoint = f"{base_url}/stitch-images"

# 测试参数
params = {
    "region_ids": "A"
}

try:
    print(f"发送请求到: {endpoint}?region_ids=A")
    start_time = time.time()
    response = requests.post(endpoint, params=params)
    end_time = time.time()

    print(f"响应状态码: {response.status_code}")
    print(f"响应耗时: {end_time - start_time:.2f}秒")

    if response.status_code == 200:
        # 保存响应的图片
        with open("stitched_result.jpg", "wb") as f:
            f.write(response.content)
        print("图片已保存为stitched_result.jpg")
    else:
        print(f"错误响应: {response.text}")
except Exception as e:
    print(f"请求发生异常: {str(e)}")