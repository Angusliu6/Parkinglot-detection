from image_stitching.images.image import Image
from starlette.datastructures import UploadFile
from io import BytesIO
import os

# 测试图片路径（使用现有测试图片）
TEST_IMAGE_PATH = r'C:\Users\18622\Desktop\TEST718\4dbd59f201c4e18445f9f6c25f22fc0d.jpg'

def test_upload_image_handling():
    images = []
    
    try:
        # 读取测试图片内容创建模拟UploadFile
        with open(TEST_IMAGE_PATH, 'rb') as f:
            file_content = f.read()
            
        # 创建模拟UploadFile对象（模拟API接收的文件）
        upload_file = UploadFile(
                filename='test_image.jpg',
                file=BytesIO(file_content)
            )
        
        # 尝试从UploadFile创建Image实例
        print(f"测试文件: {upload_file.filename} (大小: {len(file_content)}字节)")
        image_data = upload_file.file.read()
        image = Image.from_bytes(image_data)
        
        # 添加到images列表
        images.append(image)
        
        # 验证结果
        if len(images) > 0:
            print(f"测试成功: 图片已添加到列表，列表长度: {len(images)}")
            print(f"图片尺寸: {image.image.shape[1]}x{image.image.shape[0]}")
        else:
            result = f"测试失败: 图片未添加到列表\n"
            print(result)
            with open('test_upload_output.txt', 'a') as f:
                f.write(result)
            
    except FileNotFoundError:
        print(f"错误: 测试图片不存在于路径 {TEST_IMAGE_PATH}")
    except Exception as e:
        print(f"处理失败: {str(e)} (类型: {type(e).__name__})")
    finally:
        if 'upload_file' in locals():
            upload_file.file.close()

if __name__ == "__main__":
    test_upload_image_handling()