import os
from fastapi import FastAPI, UploadFile, File, Path, BackgroundTasks, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.datastructures import UploadFile as StarletteUploadFile
import uvicorn
from ultralytics import YOLO
import cv2
import numpy as np
from fastapi.responses import StreamingResponse
import io
import time
import asyncio
import json
import requests
import uuid
from pred import MODEL_WEIGHTS_PATH  # 导入pred.py中的模型路径
from images.image import Image
from matching import MultiImageMatches, PairMatch, build_homographies, find_connected_components
from rendering import multi_band_blending, set_gain_compensations, simple_blending

app = FastAPI(title="Parking Spot Detection API")

# 添加CORS中间件以允许跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应限制为具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 加载YOLO模型（只加载一次）
model = YOLO(MODEL_WEIGHTS_PATH)

def run_prediction(image):
    """Run model prediction and return boxes and classes"""
    results = model(image, conf=0.413)
    boxes = []
    classes = []
    for result in results:
        boxes.extend(result.boxes.xyxy.cpu().numpy())
        classes.extend(result.boxes.cls.cpu().numpy())
    return boxes, classes

# 图像拼接端点 - 支持从capture端点获取图像
@app.post("/stitch-images", summary="拼接多张图像")
async def stitch_images(request: Request):
    print("-------------------------")
    print("Received request for image stitching!")
    print(f"Request Headers: {request.headers}")
    print("-------------------------")

    form_data = await request.form()

    # 支持两种输入方式：直接上传图片文件 或 指定区域ID列表从capture端点获取图片
    image_objects = []
    print("--- Debug: CAMERA_MAPPING Configuration ---")
    print(f"CAMERA_MAPPING keys: {list(CAMERA_MAPPING.keys())}")
    for key, paths in CAMERA_MAPPING.items():
        print(f"Region {key}: {len(paths)} image(s)")
        for i, path in enumerate(paths):
            print(f"  {i+1}. {path}")
            print(f"  Exists: {os.path.exists(path)}")
    print("--- End Debug: CAMERA_MAPPING ---")

    # 检查是否提供了区域ID列表（优先从查询参数中获取，其次从表单数据中获取）
    region_ids = request.query_params.get("region_ids")
    if not region_ids:
        region_ids = form_data.get("region_ids")
    if region_ids:
        print(f"Received region_ids: {region_ids}")
        # 解析区域ID列表 (格式: comma-separated string like "A,B,C")
        region_id_list = [rid.strip().upper() for rid in region_ids.split(',')]
        print(f"Parsed region ID list: {region_id_list}")

        # 从capture端点逻辑获取每个区域的图片
        for region_id in region_id_list:
            try:
                image_paths = CAMERA_MAPPING.get(region_id)
                if not image_paths or not isinstance(image_paths, list):
                    raise HTTPException(status_code=400, detail=f"Region '{region_id}' is not defined or has no images.")

                # 加载该区域的所有图片
                for image_path in image_paths:
                    if not os.path.exists(image_path):
                        print(f"WARNING: Image file for region '{region_id}' not found: {image_path}")
                        continue

                    # 读取图片文件（处理中文路径）
                    try:
                        with open(image_path, 'rb') as f:
                            img_bytes = f.read()
                        nparr = np.frombuffer(img_bytes, np.uint8)
                        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                        if image is None:
                            print(f"WARNING: Failed to read image for region '{region_id}': {image_path}")
                            continue
                    except Exception as e:
                        print(f"WARNING: Exception reading image for region '{region_id}': {str(e)}")
                        continue

                    # 将OpenCV图像转换为字节流，然后创建Image对象
                    is_success, buffer = cv2.imencode(".jpg", image)
                    if not is_success:
                        print(f"WARNING: Failed to encode image for region '{region_id}': {image_path}")
                        continue

                    image_bytes = buffer.tobytes()
                    img_obj = Image.from_bytes(image_bytes)
                    print(f"Successfully loaded image for region '{region_id}': {image_path}")
                    image_objects.append(img_obj)
                    print(f"Added image to image_objects. Current count: {len(image_objects)}")
            except HTTPException as e:
                raise e
            except Exception as e:
                print(f"ERROR: Failed to process region '{region_id}': {str(e)}")
                raise HTTPException(status_code=400, detail=f"处理区域 '{region_id}' 失败: {str(e)}")

        # 检查是否有图片
        print(f"--- Final image_objects count after region processing: {len(image_objects)} ---")
        if len(image_objects) == 0:
            raise HTTPException(status_code=400, detail="未获取到任何图片")
        
        # 如果只有一张图片，直接返回
        if len(image_objects) == 1:
            img_obj = image_objects[0]
            # 将Image对象转换为OpenCV格式
            img_cv = img_obj.image
            # 编码为JPEG
            is_success, buffer = cv2.imencode(".jpg", img_cv)
            if not is_success:
                raise HTTPException(status_code=500, detail="无法编码图像")
            return StreamingResponse(io.BytesIO(buffer.tobytes()), media_type="image/jpeg")
        
        # 有两张或更多图片，进行拼接
    else:
        # 处理直接上传的图片文件
        images = []
        print("--- Debugging form_data items ---")
        for key, value in form_data.items():
            print(f"  Key: '{key}', Value Type: {type(value)}")
            if hasattr(value, 'filename'):
                print(f"    Filename: {value.filename}, Content-Type: {getattr(value, 'content_type', 'N/A')}")
            # 确保正确识别UploadFile类型并读取内容
            if isinstance(value, StarletteUploadFile) or (hasattr(value, 'filename') and hasattr(value, 'file')):
                # 统一转换为UploadFile处理
                if not isinstance(value, StarletteUploadFile):
                    value = StarletteUploadFile(filename=value.filename, file=value.file)
                print(f"    Value is UploadFile. Adding to 'images' list.")
                images.append(value)
                print(f"    Current 'images' list length: {len(images)}")
        print("--- End Debugging form_data items ---")

        print(f"Final 'images' list length before check: {len(images)}")

        if not images:
            print("ERROR: 'images' list is empty.")
            raise HTTPException(status_code=400, detail="未提供有效图像，请上传图像文件或指定区域ID列表")

        # 获取其他可选参数
        size = int(form_data.get("size")) if form_data.get("size") else None

        # 读取上传的图像文件内容
        for file in images:
            try:
                contents = await file.read()
                print(f"--- Processing file {file.filename} ---")
                print(f"  Content length: {len(contents)} bytes")
                if len(contents) == 0:
                    print("  WARNING: File content is 0 bytes!")
                    raise HTTPException(status_code=400, detail=f"文件 {file.filename} 内容为空")

                image = Image.from_bytes(contents, size=size)
                print(f"  Image '{file.filename}' successfully processed.")
                image_objects.append(image)
            except HTTPException as e:
                raise e
            except Exception as e:
                print(f"ERROR: Failed to process image {file.filename}: {str(e)} (Type: {type(e).__name__})")
                raise HTTPException(status_code=400, detail=f"处理图像 {file.filename} 失败: {str(e)}")

    # 获取其他可选参数
    multi_band_blending_flag = form_data.get("multi_band_blending", "false").lower() == "true"
    num_bands = int(form_data.get("num_bands", "5"))
    mbb_sigma = float(form_data.get("mbb_sigma", "1.0"))
    gain_sigma_n = float(form_data.get("gain_sigma_n", "10.0"))
    gain_sigma_g = float(form_data.get("gain_sigma_g", "0.1"))

    # 检查是否有图片
    if len(image_objects) == 0:
        raise HTTPException(status_code=400, detail="未获取到任何图片")
    
    # 如果只有一张图片，直接返回
    if len(image_objects) == 1:
        img_obj = image_objects[0]
        # 将Image对象转换为OpenCV格式
        img_cv = img_obj.image
        # 编码为JPEG
        is_success, buffer = cv2.imencode(".jpg", img_cv)
        if not is_success:
            raise HTTPException(status_code=500, detail="无法编码图像")
        return StreamingResponse(io.BytesIO(buffer.tobytes()), media_type="image/jpeg")
    
    # 有两张或更多图片，进行拼接

    # 计算图像特征点
    for img_obj in image_objects:
        img_obj.compute_features()

    # 图像匹配
    matcher = MultiImageMatches(image_objects)
    pair_matches: list[PairMatch] = matcher.get_pair_matches()
    pair_matches.sort(key=lambda x: len(x.matches), reverse=True)

    # 查找连通组件
    connected_components = find_connected_components(pair_matches)
    if not connected_components:
        raise HTTPException(status_code=400, detail="未找到可拼接的图像组件")

    # 构建单应矩阵
    build_homographies(connected_components, pair_matches)

    # 计算增益补偿
    for component in connected_components:
        component_matches = [pm for pm in pair_matches if pm.image_a in component]
        set_gain_compensations(
            component,
            component_matches,
            sigma_n=gain_sigma_n,
            sigma_g=gain_sigma_g
        )

    # 应用增益补偿
    for img_obj in image_objects:
        img_obj.image = (img_obj.image * img_obj.gain[np.newaxis, np.newaxis, :]).astype(np.uint8)

    # 图像融合
    if multi_band_blending_flag:
        results = [multi_band_blending(c, num_bands=num_bands, sigma=mbb_sigma) for c in connected_components]
    else:
        results = [simple_blending(c) for c in connected_components]

    # 编码结果图像
    if not results:
        raise HTTPException(status_code=500, detail="图像拼接失败")

    is_success, buffer = cv2.imencode(".jpg", results[0])
    if not is_success:
        raise HTTPException(status_code=500, detail="无法编码拼接结果")

    return StreamingResponse(io.BytesIO(buffer.tobytes()), media_type="image/jpeg")

    # 替换下面的 images 为 image_objects
    # 计算图像特征点
    for img_obj in image_objects:
        img_obj.compute_features()

    # 图像匹配
    matcher = MultiImageMatches(image_objects)
    pair_matches: list[PairMatch] = matcher.get_pair_matches()
    pair_matches.sort(key=lambda x: len(x.matches), reverse=True)

    # 查找连通组件
    connected_components = find_connected_components(pair_matches)
    if not connected_components:
        raise HTTPException(status_code=400, detail="未找到可拼接的图像组件")

    # 构建单应矩阵
    build_homographies(connected_components, pair_matches)

    # 计算增益补偿
    for component in connected_components:
        component_matches = [pm for pm in pair_matches if pm.image_a in component]
        set_gain_compensations(
            component,
            component_matches,
            sigma_n=gain_sigma_n,
            sigma_g=gain_sigma_g
        )

    # 应用增益补偿
    for img_obj in image_objects:
        img_obj.image = (img_obj.image * img_obj.gain[np.newaxis, np.newaxis, :]).astype(np.uint8)

    # 图像融合
    if multi_band_blending_flag:
        results = [multi_band_blending(c, num_bands=num_bands, sigma=mbb_sigma) for c in connected_components]
    else:
        results = [simple_blending(c) for c in connected_components]

    # 编码结果图像
    if not results:
        raise HTTPException(status_code=500, detail="图像拼接失败")

    is_success, buffer = cv2.imencode(".jpg", results[0])
    if not is_success:
        raise HTTPException(status_code=500, detail="无法编码拼接结果")

    return StreamingResponse(io.BytesIO(buffer.tobytes()), media_type="image/jpeg")

@app.post("/predict", response_description="停车位检测结果")
async def predict_parking_spots(file: UploadFile = File(...)):
    """
    上传图片以检测停车位占用状态
    返回每个检测到的停车位的边界框坐标和占用状态
    """
    # 读取上传的图片
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if image is None:
        return {"error": "无法读取图片文件"}
    
    # 运行模型预测
    boxes, classes = run_prediction(image)
    
    # 处理预测结果并绘制边界框
    for box, cls in zip(boxes, classes):
            x1, y1, x2, y2 = map(int, box)
            label = "Occupied" if int(cls) == 1 else "Empty"
            color = (0, 0, 255) if int(cls) == 1 else (255, 0, 0)  # BGR格式：红色表示占用，蓝色表示空闲
            
            # 绘制边界框
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
            
            # 绘制标签
            cv2.putText(image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
    
    # 将绘制后的图片转换为字节流
    ret, buffer = cv2.imencode('.jpg', image)
    if not ret:
        return {"error": "无法编码图片"}
    io_buf = io.BytesIO(buffer)
    
    # 返回图片流
    return StreamingResponse(io_buf, media_type="image/jpeg")



@app.post("/predict/json/{region_id}", response_description="停车位检测结果(JSON格式)")
async def predict_parking_spots_json(region_id: str, file: UploadFile):
    """
    上传图片以检测停车位占用状态，返回JSON格式结果
    包含每个停车位的边界框坐标、状态以及数量统计
    """
    # 读取上传的图片
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if image is None:
        return {"error": "无法读取图片文件"}
    
    # 运行模型预测
    boxes, classes = run_prediction(image)
    
    # 处理预测结果
    predictions = []
    total_occupied = 0
    total_empty = 0
    
    for box, cls in zip(boxes, classes):
        x1, y1, x2, y2 = map(int, box)
        status = "occupied" if int(cls) == 1 else "empty"
        
        predictions.append({
            "bbox": [x1, y1, x2, y2],
            "status": status
        })
        
        if status == "occupied":
            total_occupied += 1
        else:
            total_empty += 1
    
    return {
        "predictions": predictions,
        "summary": {
            "total_occupied": total_occupied,
            "total_empty": total_empty,
            "total_spots": total_occupied + total_empty
        }
    }


# 模拟摄像头映射
# 在实际应用中，这里应该有调用真实摄像头硬件的逻辑
# 我将使用项目中的一些现有图片作为占位符
# api.py 在 src/ 目录下, 图片在 object-detection-parking-spot-main/pred/
# 所以相对路径是 ../pred/
#base_dir = os.path.dirname(os.path.abspath(__file__))
#IMAGE_DIR = os.path.join(base_dir, '..', 'pred')
#CAMERA_MAPPING = {
    # 用一个存在的图片作为 "A" 区的摄像头
   # "A": os.path.join(IMAGE_DIR, "predicted_8545.jpg_wh860.jpg"),
    # 你可以在这里为其他区域添加更多映射
    #"B": os.path.join(IMAGE_DIR, "predicted_R.jpeg"),
#}
# 修改CAMERA_MAPPING结构，支持一个区域对应多张图片
#CAMERA_MAPPING = {
#    "A": [
#        r"C:\Users\18622\Desktop\停车位测试素材\images\微信图片_20250724111022_174.jpg",
#        r"C:\Users\18622\Desktop\停车位测试素材\images\微信图片_20250724111022_175.jpg",
#        r"C:\Users\18622\Desktop\停车位测试素材\images\微信图片_20250724111022_176.jpg",
        # 在这里添加A区的其他图片路径
        # r"C:\Users\18622\Desktop\停车位测试素材\images\A区图片2.jpg",
        # r"C:\Users\18622\Desktop\停车位测试素材\images\A区图片3.jpg",
#    ],
#    "B": [
#        r"C:\Users\18622\Desktop\停车位测试素材\images\微信图片_20250724111026_150.jpg",
#        # 在这里添加B区的其他图片路径
#    ],
#    "服装界路南侧临时停车点":[
#        r"C:\Users\18622\Desktop\停车位测试素材\images\微信图片_20250724111026_150.jpg"
#    ]
#}







# 获取当前脚本所在的目录
# base_dir = os.path.dirname(os.path.abspath(__file__)) 

# 新的图片路径指向由 frame_extractor.py 维护的实时图片
# 注意：这里我们假设一个区域只有一张“实时”图片
# 如果一个区域由多个摄像头拼接而成，抽帧服务需要为每个摄像头画面单独保存图片
LATEST_FRAMES_DIR = r"C:\\Users\\18622\\Desktop\\parking_api\\latest_frames"

CAMERA_MAPPING = {
    # 每个区域对应一张或多张由抽帧服务生成的最新图片
    "A": [
        os.path.join(LATEST_FRAMES_DIR, "A.jpg")
        #os.path.join(LATEST_FRAMES_DIR, "A_cam1.jpg"),
        #os.path.join(LATEST_FRAMES_DIR, "A_cam2.jpg"),
        # ... 如果A区域由多个摄像头组成
    ],
    "B": [
        os.path.join(LATEST_FRAMES_DIR, "B.jpg")
    ],
    "服装界路南侧临时停车点":[
        os.path.join(LATEST_FRAMES_DIR, "服装界路南侧临时停车点.jpg")
    ],
    "公司北侧":[
        os.path.join(LATEST_FRAMES_DIR, "公司北侧.jpg")
    ],
    "公司南侧":[
        os.path.join(LATEST_FRAMES_DIR, "公司南侧.jpg")
    ],
    "公司西侧":[
        os.path.join(LATEST_FRAMES_DIR, "公司西侧.jpg")
    ]
}

# 如果你的抽帧服务只为每个区域生成一张图片，可以简化为：
# CAMERA_MAPPING = {
#     "A": [os.path.join(LATEST_FRAMES_DIR, "A.jpg")],
#     "B": [os.path.join(LATEST_FRAMES_DIR, "B.jpg")],
#     "服装界路南侧临时停车点": [os.path.join(LATEST_FRAMES_DIR, "服装界路南侧临时停车点.jpg")]
# }

@app.post("/capture/{region_id}", response_description="根据区域ID捕获实时图像")
async def capture_by_region(region_id: str = Path(..., description="The ID of the region, e.g., 'A'")):
    """
    接收一个区域ID，模拟从该区域的摄像头捕获一张图片并返回。
    这是为了对接Dify工作流，该工作流需要一个图片作为输入。
    """
    region_id_upper = region_id.upper()
    image_paths = CAMERA_MAPPING.get(region_id_upper)

    if not image_paths or not isinstance(image_paths, list) or len(image_paths) == 0:
        return {"error": f"Region '{region_id}' is not defined or has no image files."}
    
    # 选择列表中的第一张图片
    image_path = image_paths[0]
    
    if not os.path.exists(image_path):
        return {"error": f"The image file for region '{region_id}' does not exist."}
    try:
        # 读取图片文件
        image = cv2.imread(image_path)
        if image is None:
            raise Exception("Failed to read image with OpenCV.")

        # 将图片编码为JPEG格式
        ret, buffer = cv2.imencode('.jpg', image)
        if not ret:
            raise Exception("Failed to encode image to .jpg format.")
        
        io_buf = io.BytesIO(buffer)
        
        # 以流的形式返回图片
        return StreamingResponse(io_buf, media_type="image/jpeg")

    except Exception as e:
        return {"error": f"An error occurred while processing the image for region '{region_id}': {str(e)}"}



# 用于存储后台任务状态和结果的简单缓存
background_tasks_cache = {}

# 用于存储车位状态历史记录的缓存
parking_status_history = {}

# 车位状态变化阈值 (秒)
STATUS_CHANGE_THRESHOLD = 30

@app.get("/get/subscribe/parking-status/{region_id}", response_description="订阅车位状态变化")
async def subscribe_parking_status(region_id: str):
    """
    订阅指定区域的车位状态变化
    当发现车位状态变化时(如从有到无), 返回变化信息
    """
    region_id_upper = region_id.upper()
    
    # 检查区域是否存在
    if region_id_upper not in CAMERA_MAPPING:
        raise HTTPException(status_code=400, detail=f"区域 '{region_id}' 未定义。")
    
    # 生成唯一的订阅ID
    subscription_id = str(uuid.uuid4())
    
    # 初始化订阅记录
    parking_status_history[subscription_id] = {
        'region_id': region_id_upper,
        'last_check_time': time.time(),
        'last_available_spots': None
    }
    
    return {
        'subscription_id': subscription_id,
        'message': f"成功订阅区域 {region_id} 的车位状态变化"
    }

@app.get("/check/parking-status/{subscription_id}", response_description="检查车位状态变化")
async def check_parking_status(subscription_id: str):
    """
    检查指定订阅ID的车位状态变化
    如果发现变化，返回变化信息
    """
    # 检查订阅是否存在
    if subscription_id not in parking_status_history:
        raise HTTPException(status_code=404, detail=f"订阅ID '{subscription_id}' 不存在。")
    
    subscription = parking_status_history[subscription_id]
    region_id = subscription['region_id']
    current_time = time.time()
    
    # 检查是否超过阈值时间
    if current_time - subscription['last_check_time'] < STATUS_CHANGE_THRESHOLD:
        return {
            'status': 'no_change',
            'message': f"请在 {STATUS_CHANGE_THRESHOLD} 秒后再次检查"
        }
    
    # 更新检查时间
    subscription['last_check_time'] = current_time
    
    try:
        # 获取当前车位状态
        current_result = await predict_stitch_parking_spots(region_id)
        current_available = current_result.get('summary', {}).get('total_empty', 0)
        
        # 比较与上次状态
        if subscription['last_available_spots'] is not None:
            last_available = subscription['last_available_spots']
            
            # 检查是否有变化
            if current_available < last_available:
                # 车位减少
                change_count = last_available - current_available
                subscription['last_available_spots'] = current_available
                
                return {
                    'status': 'changed',
                    'message': f"区域 {region_id} 的车位状态发生变化",
                    'change_type': 'decrease',
                    'change_count': change_count,
                    'current_available': current_available,
                    'last_available': last_available
                }
            elif current_available > last_available:
                # 车位增加
                change_count = current_available - last_available
                subscription['last_available_spots'] = current_available
                
                return {
                    'status': 'changed',
                    'message': f"区域 {region_id} 的车位状态发生变化",
                    'change_type': 'increase',
                    'change_count': change_count,
                    'current_available': current_available,
                    'last_available': last_available
                }
        
        # 更新最后可用车位数量
        subscription['last_available_spots'] = current_available
        
        return {
            'status': 'no_change',
            'message': f"区域 {region_id} 的车位状态无变化",
            'current_available': current_available
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检查车位状态时发生错误: {str(e)}")

# 用于存储后台任务状态和结果的简单缓存
background_tasks_cache = {}


@app.post("/predict/stitch/{region_id}", response_description="拼接图像后停车位检测结果(JSON格式)")
async def predict_stitch_parking_spots(region_id: str):
    """
    根据区域ID获取拼接后的图像，然后检测停车位占用状态，返回JSON格式结果
    包含空闲车位数量等统计信息
    """
    region_id_upper = region_id.upper()
    image_paths = CAMERA_MAPPING.get(region_id_upper)

    if not image_paths or not isinstance(image_paths, list) or len(image_paths) == 0:
        raise HTTPException(status_code=400, detail=f"区域 '{region_id}' 未定义或没有图像文件。")

    # 加载该区域的所有图片
    image_objects = []
    for image_path in image_paths:
        # 检查是否是URL
        is_url = image_path.startswith(('http://', 'https://'))

        # 读取图片
        try:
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

            nparr = np.frombuffer(img_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if image is None:
                print(f"WARNING: 无法读取区域 '{region_id}' 的图像: {image_path}")
                continue
        except Exception as e:
            print(f"WARNING: 读取区域 '{region_id}' 的图像时发生异常: {str(e)}")
            continue

        # 将OpenCV图像转换为字节流，然后创建Image对象
        is_success, buffer = cv2.imencode(".jpg", image)
        if not is_success:
            print(f"WARNING: 无法编码区域 '{region_id}' 的图像: {image_path}")
            continue

        image_bytes = buffer.tobytes()
        img_obj = Image.from_bytes(image_bytes)
        print(f"成功加载区域 '{region_id}' 的图像: {image_path}")
        image_objects.append(img_obj)

    # 检查是否有图片
    if len(image_objects) == 0:
        raise HTTPException(status_code=400, detail="未获取到任何图片")

    # 如果只有一张图片，直接使用
    if len(image_objects) == 1:
        stitched_image = image_objects[0].image
    else:
        # 多张图片需要拼接
        # 计算图像特征点
        for img_obj in image_objects:
            img_obj.compute_features()

        # 图像匹配
        matcher = MultiImageMatches(image_objects)
        pair_matches: list[PairMatch] = matcher.get_pair_matches()
        pair_matches.sort(key=lambda x: len(x.matches), reverse=True)

        # 查找连通组件
        connected_components = find_connected_components(pair_matches)
        if not connected_components:
            raise HTTPException(status_code=400, detail="未找到可拼接的图像组件")

        # 构建单应矩阵
        build_homographies(connected_components, pair_matches)

        # 计算增益补偿
        for component in connected_components:
            component_matches = [pm for pm in pair_matches if pm.image_a in component]
            set_gain_compensations(
                component,
                component_matches,
                sigma_n=10.0,
                sigma_g=0.1
            )

        # 应用增益补偿
        for img_obj in image_objects:
            img_obj.image = (img_obj.image * img_obj.gain[np.newaxis, np.newaxis, :]).astype(np.uint8)

        # 图像融合
        results = [simple_blending(c) for c in connected_components]

        if not results:
            raise HTTPException(status_code=500, detail="图像拼接失败")

        stitched_image = results[0]

    # 对拼接后的图像进行停车位检测
    boxes, classes = run_prediction(stitched_image)

    # 处理预测结果
    predictions = []
    total_occupied = 0
    total_empty = 0

    for box, cls in zip(boxes, classes):
        x1, y1, x2, y2 = map(int, box)
        status = "occupied" if int(cls) == 1 else "empty"

        predictions.append({
            "bbox": [x1, y1, x2, y2],
            "status": status
        })

        if status == "occupied":
            total_occupied += 1
        else:
            total_empty += 1

    return {
        "region_id": region_id_upper,
        "predictions": predictions,
        "summary": {
            "total_occupied": total_occupied,
            "total_empty": total_empty,
            "total_spots": total_occupied + total_empty
        }
    }


# 用于存储后台任务状态和结果的简单缓存
background_tasks_cache = {}

async def perform_monitoring(task_id: str, region_id: str):
    """在后台执行监控的函数"""
    max_checks = 3
    checks = 0
    final_result = {}

    for i in range(max_checks):
        try:
            # 直接调用内部逻辑获取图片，而不是通过HTTP请求
            image_path = CAMERA_MAPPING.get(region_id.upper())
            if not image_path or not os.path.exists(image_path):
                final_result = {'error': f"Region '{region_id}' is not defined or the image file does not exist."}
                break
            
            image = cv2.imread(image_path)
            if image is None:
                final_result = {'error': f"Failed to read image with OpenCV for region {region_id}."}
                break

            boxes, classes = run_prediction(image)
            predictions = []
            total_occupied = 0
            total_empty = 0
            for box, cls in zip(boxes, classes):
                x1, y1, x2, y2 = map(int, box)
                status = "occupied" if int(cls) == 1 else "empty"
                predictions.append({"bbox": [x1, y1, x2, y2], "status": status})
                if status == "occupied":
                    total_occupied += 1
                else:
                    total_empty += 1
            
            final_result = {
                "predictions": predictions,
                "summary": {
                    "total_occupied": total_occupied,
                    "total_empty": total_empty,
                    "total_spots": total_occupied + total_empty
                },
                "monitoring_status": {
                    "check_count": i + 1,
                    "max_checks": max_checks,
                    "region_id": region_id
                }
            }

            # 如果没有空位了，就提前结束
            if total_empty == 0:
                break
            
            # 在两次检查之间暂停，最后一次除外
            if i < max_checks - 1:
                await asyncio.sleep(60)

        except requests.RequestException as e:
            final_result = {'error': f"Error calling capture API for {region_id}: {e}"}
            break

    # 将最终结果存入缓存
    background_tasks_cache[task_id] = {"status": "completed", "result": final_result}
    print(f"Task {task_id} completed.")

@app.get("/monitor/{region_id}")
async def monitor_region_start(region_id: str, background_tasks: BackgroundTasks):
    """启动后台监控任务并返回一个任务ID"""
    task_id = str(uuid.uuid4())
    background_tasks_cache[task_id] = {"status": "running", "result": None}
    background_tasks.add_task(perform_monitoring, task_id, region_id)
    return {"task_id": task_id, "status": "monitoring_started"}

@app.get("/monitor/status/{task_id}")
async def get_monitor_status(task_id: str):
    """根据任务ID查询监控状态和结果"""
    task = background_tasks_cache.get(task_id)
    if not task:
        return {"error": "Task ID not found"}
    return task



if __name__ == "__main__":
    # 启动FastAPI服务器
    #uvicorn.run(app, host="localhost", port=8002)
    uvicorn.run(app, host="localhost", port=8002)