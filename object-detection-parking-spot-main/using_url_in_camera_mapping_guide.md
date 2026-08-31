# 在CAMERA_MAPPING中使用URL图片路径指南

## 概述
本指南介绍如何在`api.py`文件的`CAMERA_MAPPING`中配置摄像头URL图片路径，实现直接从网络读取摄像头图片而无需先下载到本地。

## 前提条件
1. 已修改`api.py`文件以支持从URL读取图片（已完成）
2. 具有可访问的摄像头图片URL
3. 有权限修改`api.py`文件

## 配置方法

### 步骤1: 打开api.py文件
定位并打开`src/api.py`文件，找到`CAMERA_MAPPING`定义（大约在第401-414行）。

### 步骤2: 修改CAMERA_MAPPING
在`CAMERA_MAPPING`字典中，您可以为每个区域添加URL图片路径。URL路径需要以`http://`或`https://`开头。

### 示例配置
```python
CAMERA_MAPPING = {
    "A": [
        # 本地图片路径
        r"C:\Users\18622\Desktop\停车位测试素材\images\微信图片_20250724111022_174.jpg",
        r"C:\Users\18622\Desktop\停车位测试素材\images\微信图片_20250724111022_175.jpg",
        # 网络图片URL
        "http://example.com/camera1.jpg",
    ],
    "B": [
        # 纯URL配置
        "http://example.com/camera2.jpg",
        "http://example.com/camera3.jpg",
    ],
    "C": [
        # 混合配置
        "https://example.com/camera4.jpg",
        r"C:\Users\18622\Desktop\停车位测试素材\images\微信图片_20250724111026_150.jpg",
    ],
}
```

## 测试方法
1. 使用提供的`test_url_images.py`脚本进行测试：
   ```
   cd c:\Users\18622\Desktop\internship_program\object-detection-parking-spot-main 2\object-detection-parking-spot-main
   python test_url_images.py
   ```

2. 脚本会测试三种场景：
   - 纯URL图片
   - 混合URL和本地路径
   - 无效URL（应抛出异常）

## 注意事项
1. 确保URL是可访问的，并且网络连接稳定
2. URL图片路径必须以`http://`或`https://`开头
3. 系统会自动处理URL和本地路径的混合配置
4. 对于URL图片，系统会使用`requests`库进行下载，超时时间为10秒
5. 如果URL图片无法访问或下载失败，系统会记录警告并继续尝试其他图片
6. 建议为重要区域同时配置本地备用图片，以提高系统可靠性
7. 在生产环境中，考虑添加缓存机制以减少网络请求和提高性能

## 故障排除
- **URL图片无法加载**: 检查URL是否正确、网络连接是否正常、目标网站是否可访问
- **性能问题**: 对于频繁访问的URL图片，考虑添加本地缓存
- **超时错误**: 可以修改`api.py`中的`timeout`参数（当前设置为10秒）

## 示例代码修改说明
我们对`api.py`文件进行了以下修改以支持URL图片：

```python
# 检查是否是URL
is_url = image_path.startswith(('http://', 'https://'))

# 读取图片
if is_url:
    # 从URL读取图片
    response = requests.get(image_path, timeout=10)
    response.raise_for_status()
    img_bytes = response.content
else:
    # 从本地文件读取图片
    if not os.path.exists(image_path):
        print(f"WARNING: 区域 '{region_id}' 的图像文件未找到: {image_path}")
        continue
    with open(image_path, 'rb') as f:
        img_bytes = f.read()
```

这段代码会自动检测图片路径是否为URL，并相应地从网络或本地文件系统读取图片。