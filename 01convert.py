import os
import shutil
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 指定输入和输出文件夹路径
input_folder = r"C:\Users\18622\Desktop\train_all_by_myself\parking-space.v1i.yolov8-obb\valid\labels"
output_folder = r"C:\Users\18622\Desktop\train_all_by_myself\parking-space.v1i.yolov8-obb\valid\labels_converted"

# 确保输出文件夹存在并备份原始文件
if not os.path.exists(output_folder):
    os.makedirs(output_folder)
    logger.info(f"创建输出文件夹: {output_folder}")
else:
    # 备份已存在的输出文件
    backup_folder = output_folder + '_backup'
    if not os.path.exists(backup_folder):
        os.makedirs(backup_folder)
        logger.info(f"创建备份文件夹: {backup_folder}")
    for f in os.listdir(output_folder):
        if f.endswith('.txt'):
            shutil.copy2(os.path.join(output_folder, f), backup_folder)
            logger.info(f"备份文件: {f} 到 {backup_folder}")

# 遍历文件夹中的所有 txt 文件
import traceback

try:
    # 检查输入文件夹是否存在
    if not os.path.exists(input_folder):
        print(f"错误: 输入文件夹不存在 - {input_folder}")
        exit(1)

    # 获取所有txt文件
    txt_files = [f for f in os.listdir(input_folder) if f.endswith('.txt')]
    print(f"找到 {len(txt_files)} 个txt文件，开始处理...")

    # 遍历文件夹中的所有 txt 文件
    for filename in txt_files:
        # if filename.endswith(".txt"):
        input_path = os.path.join(input_folder, filename)
        output_path = os.path.join(output_folder, filename)
        print(f"处理文件: {filename} -> {output_path}")
        
        # 读取输入文件并处理
        # 验证输入文件存在且非空
        if not os.path.exists(input_path):
            logger.error(f"输入文件不存在: {input_path}")
            continue
        if os.path.getsize(input_path) == 0:
            logger.warning(f"输入文件为空: {input_path}")
            continue
        
        try:
            with open(input_path, 'r') as infile, open(output_path, 'w') as outfile:
                line_count = 0
                written_count = 0
                for line in infile:
                    line_count += 1
                    parts = line.strip().split()
                    if len(parts) > 0:
                        classid = parts[0]
                        new_classid = '0' if classid == '1' else '1'
                        new_line = ' '.join([new_classid] + parts[1:])
                        outfile.write(new_line + '\n')
                        written_count += 1
                logger.info(f"处理完成: {input_path} -> {output_path}, 读取 {line_count} 行, 写入 {written_count} 行")
        except Exception as e:
            logger.error(f"处理文件时出错 {input_path}: {str(e)}")
            continue
            for line in infile:
                # 按空格分割每行
                parts = line.strip().split()
                if len(parts) > 0:
                    # 获取 classid
                    classid = parts[0]
                    # 互换 0 和 1
                    new_classid = '0' if classid == '1' else '1'
                    # 替换第一列并保留其他列
                    new_line = ' '.join([new_classid] + parts[1:])
                    # 写入新行到输出文件
                    outfile.write(new_line + '\n')

    # 验证输出文件数量
    output_files = [f for f in os.listdir(output_folder) if f.endswith('.txt')]
    print(f"处理完成！输入文件: {len(txt_files)}, 输出文件: {len(output_files)}")
except Exception as e:
    print(f"处理过程中发生错误: {str(e)}")
    traceback.print_exc()
print("处理完成！")