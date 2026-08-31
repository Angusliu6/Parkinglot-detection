import json
import os
from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel
from typing import List, Optional
import requests
import uuid

app = FastAPI(title="Parking Favorite API")

# 存储收藏数据的文件路径
FAVORITE_FILE = os.path.join(os.path.dirname(__file__), "favorites.json")

# Dify工作流API配置
DIFY_API_ENDPOINT = "https://workshop-dify.psynclabs.com/v1/workflows/run"
DIFY_API_KEY = "app-gYuKMmOv3FyqqyiwZRiO6MFE"
#DIFY_API_KEY = "app-BqxUh8C0D1rw5asjGUMUWXIz"

# 定义收藏模型
class Favorite(BaseModel):
    user_id: str
    region_id: str
    name: Optional[str] = None

# 初始化收藏数据文件
if not os.path.exists(FAVORITE_FILE):
    with open(FAVORITE_FILE, 'w', encoding='utf-8') as f:
        json.dump({}, f, ensure_ascii=False, indent=2)

# 加载收藏数据
def load_favorites():
    with open(FAVORITE_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

# 保存收藏数据
def save_favorites(favorites):
    with open(FAVORITE_FILE, 'w', encoding='utf-8') as f:
        json.dump(favorites, f, ensure_ascii=False, indent=2)

# 获取用户收藏的停车位区域
@app.get("/favorites/{user_id}", response_description="用户收藏的停车位区域")
async def get_user_favorites(user_id: str = Path(..., description="用户ID")):
    """
    获取指定用户收藏的所有停车位区域
    """
    favorites = load_favorites()
    user_favorites = favorites.get(user_id, {}).get("regions", [])
    return {
        "user_id": user_id,
        "favorites": user_favorites,
        "count": len(user_favorites)
    }

# 添加收藏的停车位区域
@app.post("/favorites/{user_id}/{region_id}", response_description="添加收藏")
async def add_favorite(
    user_id: str = Path(..., description="用户ID"),
    region_id: str = Path(..., description="区域ID，如A、B、服装界路南侧临时停车点"),
    name: Optional[str] = Query(None, description="收藏区域的自定义名称")
):
    """
    为指定用户添加一个收藏的停车位区域
    每个用户最多可以收藏3个区域
    """
    favorites = load_favorites()
    
    # 初始化用户数据（如果不存在）
    if user_id not in favorites:
        favorites[user_id] = {
            "regions": []
        }
    
    user_favorites = favorites[user_id]["regions"]
    
    # 检查是否已达到收藏上限
    if len(user_favorites) >= 3:
        raise HTTPException(status_code=400, detail="每个用户最多只能收藏3个停车位区域")
    
    # 检查是否已经收藏了该区域
    for fav in user_favorites:
        if fav["region_id"] == region_id:
            raise HTTPException(status_code=400, detail=f"区域 {region_id} 已经被收藏")
    
    # 添加新收藏
    new_favorite = {
        "region_id": region_id,
        "name": name if name else region_id,
        "created_at": str(uuid.uuid4())[:8]  # 生成简单的唯一标识符
    }
    
    user_favorites.append(new_favorite)
    save_favorites(favorites)
    
    return {
        "status": "success",
        "message": f"成功收藏区域 {region_id}",
        "favorite": new_favorite
    }

# 删除收藏的停车位区域
@app.delete("/favorites/{user_id}/{region_id}", response_description="删除收藏")
async def delete_favorite(
    user_id: str = Path(..., description="用户ID"),
    region_id: str = Path(..., description="区域ID")
):
    """
    删除指定用户收藏的某个停车位区域
    """
    favorites = load_favorites()
    
    if user_id not in favorites or "regions" not in favorites[user_id]:
        raise HTTPException(status_code=404, detail="用户不存在或没有收藏区域")
    
    user_favorites = favorites[user_id]["regions"]
    
    # 查找并删除收藏
    found = False
    for i, fav in enumerate(user_favorites):
        if fav["region_id"] == region_id:
            deleted = user_favorites.pop(i)
            found = True
            break
    
    if not found:
        raise HTTPException(status_code=404, detail=f"未找到收藏的区域 {region_id}")
    
    save_favorites(favorites)
    
    return {
        "status": "success",
        "message": f"成功取消收藏区域 {region_id}",
        "deleted": deleted
    }

# 一键查询收藏的停车位区域状态
@app.get("/favorites/{user_id}/query", response_description="一键查询收藏区域状态")
async def query_favorite_statuses(user_id: str = Path(..., description="用户ID")):
    """
    一键查询用户收藏的所有停车位区域的状态
    调用Dify工作流API获取结果
    """
    favorites = load_favorites()
    
    if user_id not in favorites or not favorites[user_id]["regions"]:
        raise HTTPException(status_code=404, detail="用户没有收藏任何停车位区域")
    
    user_favorites = favorites[user_id]["regions"]
    region_ids = [fav["region_id"] for fav in user_favorites]
    
    # 构造查询命令
    query_command = f"查询收藏的停车位区域状态: {', '.join(region_ids)}"
    
    # 调用Dify工作流API
    try:
        response = requests.post(
            DIFY_API_ENDPOINT,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {DIFY_API_KEY}"
            },
            json={
                "inputs": {
                    "user_query": query_command
                },
                "response_mode": "blocking",
                "user": user_id
            }
        )
        
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Dify工作流调用失败: {response.text}")
        
        result = response.json()
        
        # 提取文本和音频URL
        response_text = result.get("data", {}).get("outputs", {}).get("text", "")
        audio_url = None
        
        if result.get("data", {}).get("outputs", {}).get("audio_url"):
            audio_urls = result["data"]["outputs"]["audio_url"]
            if isinstance(audio_urls, list) and len(audio_urls) > 0:
                audio_url = audio_urls[0].get("presigned_url")
        
        return {
            "status": "success",
            "query_command": query_command,
            "response_text": response_text,
            "audio_url": audio_url
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询收藏区域状态时发生错误: {str(e)}")