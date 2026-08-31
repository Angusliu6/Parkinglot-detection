# Parkinglot Detection · 智能停车场检测系统

一个覆盖“数据训练—图像拼接—停车位识别—后端服务—移动端展示”的智能停车解决方案。项目基于 YOLO/YOLO-OBB 检测空闲与占用车位，通过 OpenCV 完成多摄像头画面拼接，并提供 FastAPI 接口、Web 页面和 Flutter 停车助手客户端。

![停车位检测示例](object-detection-parking-spot-main/examples.png)

## 项目亮点

- **停车位目标检测**：支持普通边界框和旋转边界框（OBB），区分空闲与占用车位。
- **多摄像头图像拼接**：使用特征匹配、单应性估计、增益补偿和多频段融合生成全景图。
- **实时推理 API**：提供图片上传、区域抓拍、拼接检测、状态订阅和监控任务接口。
- **完整训练流程**：包含 PKLot 数据预处理、训练、微调、评估、推理与可视化脚本。
- **跨端应用**：包括静态 Web 界面以及支持登录、定位、收藏和停车场查询的 Flutter 客户端。
- **实验结果留档**：仓库保留训练参数、评估曲线、检测示例和性能分析结果，便于复现实验。

## 系统架构

```mermaid
flowchart LR
    C[停车场摄像头 / 图片] --> S[OpenCV 图像拼接]
    S --> Y[YOLO / YOLO-OBB 检测]
    Y --> A[FastAPI 服务]
    A --> W[Web 界面]
    A --> F[Flutter 停车助手]
    A --> R[状态订阅与分析结果]
```

## 目录结构

```text
Parkinglot-detection/
├─ object-detection-parking-spot-main/  # 核心检测、训练、FastAPI 与 Web
│  ├─ src/                              # 训练、推理、拼接和 API 源码
│  ├─ configs/                          # 训练配置、曲线和小型权重
│  ├─ results/                          # 检测与评估结果
│  └─ web/                              # Web 页面及验证码服务
├─ parking_assistant/                   # Flutter 停车助手
├─ image-stitching-main_fromGithub/     # 独立图像拼接模块
├─ analysis_results/                    # 检测效果与性能分析
├─ workflow_test_results/               # 工作流测试结果
├─ configs/                             # 外层模型及训练配置
└─ *.pt                                 # YOLO 模型权重（Git LFS）
```

## 环境要求

- Python 3.10（推荐，与 `environment.yml` 一致）
- Conda，或支持虚拟环境的 Python
- Git LFS（拉取模型权重时需要）
- 可选：NVIDIA GPU 与对应版本的 CUDA
- Flutter SDK 3.x（仅运行 Flutter 客户端时需要）

## 获取代码和模型

模型文件使用 Git LFS 管理：

```bash
git lfs install
git clone https://github.com/Angusliu6/Parkinglot-detection.git
cd Parkinglot-detection
git lfs pull
```

## 快速开始

### 1. 创建 Python 环境

推荐使用 Conda：

```bash
cd object-detection-parking-spot-main
conda env create -f environment.yml
conda activate object-detection-parking-spot
pip install -r requirements.txt
```

如果使用 NVIDIA GPU，请根据本机 CUDA 版本参考 PyTorch 官方安装方式选择对应的 `torch`、`torchvision` 和 `torchaudio`。

### 2. 准备数据集

训练流程使用 [PKLot 数据集](https://public.roboflow.com/object-detection/pklot)。下载并解压后，将数据放到：

```text
object-detection-parking-spot-main/data/preprocessed/
```

数据集和本地缓存体积较大，因此未纳入本仓库。请检查数据集中的 `data.yaml` 路径是否与本机目录一致。

### 3. 运行推理

PowerShell 示例：

```powershell
$env:PARKING_MODEL_PATH="..\yolo11x-pkl0912-V1.pt"
$env:PARKING_TEST_IMAGES="data\preprocessed\test\images"
python src\pred.py
```

旋转框模型：

```powershell
$env:PARKING_OBB_MODEL_PATH="..\yolo11x-obb_pklot0913.pt"
python src\pred_obb.py
```

也可以使用带参数的批量检测脚本：

```bash
python batch_detect.py --help
```

### 4. 启动检测 API

在 `object-detection-parking-spot-main` 目录中：

```powershell
$env:PARKING_MODEL_PATH="..\yolo11x-pkl0912-V1.pt"
cd src
python api.py
```

检测服务默认地址为 `http://localhost:8002`，交互式接口文档位于 `http://localhost:8002/docs`。

主要接口包括：

| 接口 | 功能 |
| --- | --- |
| `POST /predict` | 上传图片并返回检测结果 |
| `POST /predict/json/{region_id}` | 返回指定区域的 JSON 检测结果 |
| `POST /stitch-images` | 拼接多张摄像头图片 |
| `POST /predict/stitch/{region_id}` | 拼接后执行停车位检测 |
| `POST /capture/{region_id}` | 获取区域摄像头画面 |
| `GET /monitor/{region_id}` | 启动区域状态监控 |

### 5. 启动 Web 页面

```bash
python web/run_server.py
```

浏览器访问 `http://localhost:8080`。邮件验证码服务使用 `web/api.py`，相关邮箱参数通过环境变量配置，示例见 `.env.example`。

### 6. 运行 Flutter 客户端

```bash
cd ../parking_assistant
flutter pub get
flutter run
```

真机或 Android 模拟器无法直接使用电脑端的 `localhost`。运行前请根据部署环境修改 `parking_assistant/lib/api/parking_api.dart` 中的后端地址。

## 训练与评估

在核心项目目录运行完整流程：

```bash
python main.py
```

该入口依次执行数据预处理、训练、评估和推理。也可以分别运行：

```bash
python src/data.py
python src/train.py
python src/eval.py
python src/infer.py
```

训练会消耗较多时间和显存；只体验系统时建议直接使用仓库中的预训练权重。

## 模型与仓库说明

- `.pt` 模型权重通过 Git LFS 保存，普通 ZIP 下载或未安装 Git LFS 的克隆可能只得到指针文件。
- 未提交 PKLot 原始数据、Conda/venv、Flutter 构建目录、缓存、数据库及本机 IDE 配置。
- `image-stitching-main_fromGithub/image_stitching` 为图像拼接模块，来源和许可证见其子目录 README 与 LICENSE。
- 核心停车位检测代码的许可证见 `object-detection-parking-spot-main/LICENSE`。

## 安全提示

邮件账号、SMTP 授权码和其他凭据只应通过环境变量提供，切勿提交真实 `.env` 文件。当前服务配置面向本地开发；公网部署前应限制 CORS、增加鉴权并使用生产级进程管理方式。
