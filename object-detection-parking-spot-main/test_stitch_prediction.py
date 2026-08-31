import requests
import json

# 测试新端点 /predict/stitch/{region_id}
region_id = 'A'  # 可以根据需要修改区域ID
base_url = 'http://localhost:8002'
url = f'{base_url}/predict/stitch/{region_id}'

print(f'测试端点: {url}')

try:
    # 发送POST请求到新端点
    response = requests.post(url)
    
    # 检查响应状态码
    if response.status_code == 200:
        # 解析JSON响应
        result = response.json()
        print('测试成功! 响应结果:')
        print(json.dumps(result, ensure_ascii=False, indent=2))
        
        # 提取并显示空闲车位信息
        summary = result.get('summary', {})
        print(f'\n区域 {result.get("region_id", region_id)} 停车位统计:')
        print(f'总车位: {summary.get("total_spots", 0)}')
        print(f'已占用: {summary.get("total_occupied", 0)}')
        print(f'空闲: {summary.get("total_empty", 0)}')
    else:
        print(f'测试失败! 状态码: {response.status_code}')
        print(f'响应内容: {response.text}')

except requests.exceptions.RequestException as e:
    print(f'请求发生异常: {str(e)}')
    print('提示: 请确保API服务器正在运行，并且端点URL正确。')