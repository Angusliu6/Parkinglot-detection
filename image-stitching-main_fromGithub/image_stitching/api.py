from fastapi import FastAPI, File, HTTPException, Request
from starlette.datastructures import UploadFile
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
from io import BytesIO
from images.image import Image
from matching import MultiImageMatches, PairMatch, build_homographies, find_connected_components
from rendering import multi_band_blending, set_gain_compensations, simple_blending

app = FastAPI(title="图像拼接API服务")

# 添加CORS支持
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.post("/stitch-images", summary="拼接多张图像")
async def stitch_images(request: Request):
    print("-------------------------")
    print("Received request!")
    print(f"Request Headers: {request.headers}")
    print("-------------------------")

    form_data = await request.form()

    images = []
    print("--- Debugging form_data items ---")
    for key, value in form_data.items():
        print(f"  Key: '{key}', Value Type: {type(value)}")
        if hasattr(value, 'filename'):
            print(f"    Filename: {value.filename}, Content-Type: {getattr(value, 'content_type', 'N/A')}")
        # 确保正确识别UploadFile类型并读取内容
        if isinstance(value, UploadFile) or (hasattr(value, 'filename') and hasattr(value, 'file')):
            # 统一转换为UploadFile处理
            if not isinstance(value, UploadFile):
                value = UploadFile(filename=value.filename, file=value.file)
            print(f"    Value is already UploadFile. Attempting to add to 'images' list.")
            images.append(value)
            # ✨ 新增调试打印：实时显示 images 列表长度 ✨
            print(f"    Current 'images' list length: {len(images)}")
    print("--- End Debugging form_data items ---")

    # ✨ 新增调试打印：最终 images 列表长度 ✨
    print(f"Final 'images' list length before check: {len(images)}")

    if not images:
        print("ERROR: 'images' list is empty despite form_data items being UploadFile.")
        raise HTTPException(status_code=400, detail="未提供有效图像")

    # 获取其他可选参数
    size = int(form_data.get("size")) if form_data.get("size") else None
    multi_band_blending = form_data.get("multi_band_blending", "false").lower() == "true"
    num_bands = int(form_data.get("num_bands", "5"))
    mbb_sigma = float(form_data.get("mbb_sigma", "1.0"))
    gain_sigma_n = float(form_data.get("gain_sigma_n", "10.0"))
    gain_sigma_g = float(form_data.get("gain_sigma_g", "0.1"))

    # 读取上传的图像文件内容
    image_objects = []
    for file in images:
        try:
            contents = await file.read()
            # ✨ 新增调试打印：文件内容长度 ✨
            print(f"--- Debugging file content for {file.filename} ---")
            print(f"  Content length from file.read(): {len(contents)} bytes")
            if len(contents) == 0:
                print("  WARNING: File content is 0 bytes! This will cause '无法解码图像数据'.")
            # ✨ 结束新增调试打印 ✨

            image = Image.from_bytes(contents, size=size)
            print(f"  Image '{file.filename}' successfully processed by Image.from_bytes.")
            image_objects.append(image)
        except Exception as e:
            print(f"ERROR: Failed to process image {file.filename}: {str(e)} (Type: {type(e).__name__})")
            raise HTTPException(status_code=400, detail=f"处理图像 {file.filename} 失败: {str(e)} (类型: {type(e).__name__})")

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
    if multi_band_blending:
        results = [multi_band_blending(c, num_bands=num_bands, sigma=mbb_sigma) for c in connected_components]
    else:
        results = [simple_blending(c) for c in connected_components]

    # 编码结果图像
    if not results:
        raise HTTPException(status_code=500, detail="图像拼接失败")

    is_success, buffer = cv2.imencode(".jpg", results[0])
    if not is_success:
        raise HTTPException(status_code=500, detail="无法编码拼接结果")

    return StreamingResponse(BytesIO(buffer.tobytes()), media_type="image/jpeg")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8002)