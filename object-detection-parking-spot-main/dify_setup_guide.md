# Dify中设置 `/predict/stitch/{region_id}` 端点指南

## 端点概述

`/predict/stitch/{region_id}` 是一个POST端点，用于根据区域ID获取拼接后的图像，然后检测停车位占用状态，返回JSON格式结果。

- **请求类型**：POST
- **URL**：`http://localhost:8002/predict/stitch/{region_id}`
- **路径参数**：`region_id`（区域标识符，如 'A' 或 'B'）
- **请求体**：无
- **响应格式**：JSON，包含停车位检测结果和统计信息

## Dify设置步骤

### 1. 添加HTTP请求节点

在Dify工作流中添加一个"HTTP请求"节点，并进行如下配置：

#### 基本设置
- **请求方法**：POST
- **URL**：`http://localhost:8002/predict/stitch/{{region_id}}`
  > 注意：`{{region_id}}` 是一个变量，需要根据实际情况替换为具体的区域ID，如 'A' 或通过前面节点传递的变量

#### 头部设置
无需添加特殊头部，保持默认即可。

#### 参数设置
无需添加查询参数，因为区域ID是通过URL路径传递的。

#### 请求体设置
- **请求体类型**：none（不需要请求体）

### 2. 配置响应处理

根据需要配置响应处理，提取有用信息。端点返回的JSON格式如下：

```json
{
  "region_id": "A",
  "predictions": [
    {
      "bbox": [x1, y1, x2, y2],
      "status": "occupied" or "empty"
    },
    ...
  ],
  "summary": {
    "total_occupied": 占用车位数量,
    "total_empty": 空闲车位数量,
    "total_spots": 总车位数
  }
}
```

可以使用Dify的变量提取功能，从响应中提取如下信息：
- `{{response.json().summary.total_empty}}`：空闲车位数量
- `{{response.json().summary.total_occupied}}`：占用车位数量
- `{{response.json().summary.total_spots}}`：总车位数

### 3. 错误处理

添加错误处理逻辑，以应对可能的异常情况：
- 区域ID不存在或没有图像文件（400错误）
- 无法获取图片（400错误）
- 图像拼接失败（500错误）

## 示例工作流

1. **输入节点**：接收用户输入的区域ID
2. **HTTP请求节点**：调用 `/predict/stitch/{region_id}` 端点
3. **条件判断节点**：检查响应是否成功
4. **输出节点**：显示停车位统计信息（空闲数量、占用数量等）

## 测试方法

1. 确保API服务器正在运行
2. 在Dify中配置好HTTP请求节点
3. 运行工作流，输入区域ID（如 'A'）
4. 查看输出结果，确认是否成功获取停车位统计信息

## 注意事项

1. 确保API服务器和Dify工作流在同一网络环境下，能够相互访问
2. 替换URL中的 `localhost:8002` 为实际的API服务器地址和端口
3. 区域ID必须是CAMERA_MAPPING中定义的有效区域（如 'A'、'B' 等）
4. 如果遇到连接问题，检查API服务器是否正常运行，以及防火墙设置是否允许访问