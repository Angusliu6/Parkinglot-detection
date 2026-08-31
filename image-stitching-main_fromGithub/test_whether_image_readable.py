from image_stitching.src.images import Image # 修正导入路径
import os

file_path = 'C:\\Users\\18622\\Desktop\\TEST718\\4dbd59f201c4e18445f9f6c25f22fc0d.jpg' # 替换为你的图片路径

if not os.path.exists(file_path):
    print(f"错误：文件不存在: {file_path}")
else:
    try:
        with open(file_path, 'rb') as f:
            contents = f.read()
        print(f"文件 {file_path} 读取成功，长度: {len(contents)} 字节。")
        # 尝试从字节创建图片对象
        image_obj = Image.from_bytes(contents) # 不传 size，让它自动识别
        print(f"文件 {file_path} 成功解析为图片！图片尺寸: {image_obj.image.shape[1]}x{image_obj.image.shape[0]}")
    except Exception as e:
        print(f"文件 {file_path} 解析失败: {str(e)} (类型: {type(e).__name__})")