# 摄像头URL图片下载与CAMERA_MAPPING更新指南

## 概述
本文档介绍如何使用`download_images_from_url.py`脚本将摄像头拍摄的图片URL下载到本地，并更新`api.py`中的`CAMERA_MAPPING`配置。

## 前提条件
1. 已创建`download_images_from_url.py`脚本（位于`src`目录下）
2. 具有摄像头图片的URL地址
3. 有权限修改`api.py`文件

## 使用步骤

### 步骤1: 准备URL映射
打开`download_images_from_url.py`脚本，修改`main`函数中的`url_mapping`字典，将其替换为您的摄像头URL配置。格式如下：

```python
url_mapping = {
    "A": [
        "http://摄像头URL1",  # A区第一个摄像头
        "http://摄像头URL2",  # A区第二个摄像头
        # 可添加更多URL...
    ],
    "B": [
        "http://摄像头URL3",  # B区摄像头
        # 可添加更多URL...
    ]
    # 可添加更多区域...
}
```

### 步骤2: 设置保存目录
修改`save_base_dir`变量，指定图片保存的本地目录。建议保持与现有`CAMERA_MAPPING`中的路径结构一致：

```python
save_base_dir = r"C:\Users\18622\Desktop\停车位测试素材\images\from_url"
```

### 步骤3: 运行脚本下载图片
执行脚本以下载图片并生成更新后的`CAMERA_MAPPING`配置：

1. 打开命令行终端
2. 导航到脚本所在目录：
   ```
   cd c:\Users\18622\Desktop\internship_program\object-detection-parking-spot-main 2\object-detection-parking-spot-main\src
   ```
3. 运行脚本：
   ```
   python download_images_from_url.py
   ```

### 步骤4: 查看下载结果
脚本运行完成后，会在控制台输出：
- 每个图片的下载状态和保存路径
- 更新后的`CAMERA_MAPPING`配置

### 步骤5: 更新api.py中的CAMERA_MAPPING
1. 打开`api.py`文件（位于`src`目录下）
2. 找到`CAMERA_MAPPING`定义（大约在第401-414行）
3. 用脚本输出的新`CAMERA_MAPPING`配置替换原有配置

## 示例
假设脚本输出的新配置如下：

```python
CAMERA_MAPPING = {
    "A": [
        r"C:\Users\18622\Desktop\停车位测试素材\images\from_url\A\a1b2c3d4.jpg",
        r"C:\Users\18622\Desktop\停车位测试素材\images\from_url\A\e5f6g7h8.jpg",
    ],
    "B": [
        r"C:\Users\18622\Desktop\停车位测试素材\images\from_url\B\i9j0k1l2.jpg",
    ],
}
```

您需要用这段代码替换`api.py`中原来的`CAMERA_MAPPING`定义。

## 注意事项
1. 确保URL是可访问的，并且网络连接正常
2. 下载后的图片会保存在指定目录中，按区域分类
3. 脚本会为每个图片生成唯一文件名，避免命名冲突
4. 如果下载失败，脚本会输出错误信息并继续尝试其他URL
5. 建议定期运行脚本以更新本地图片，保持与摄像头拍摄的最新状态一致

## 故障排除
- **下载失败**: 检查URL是否正确、网络连接是否正常、目标网站是否可访问
- **文件权限错误**: 确保保存目录存在且具有写入权限
- **API不工作**: 确保更新后的`CAMERA_MAPPING`路径正确，且文件确实存在于指定位置