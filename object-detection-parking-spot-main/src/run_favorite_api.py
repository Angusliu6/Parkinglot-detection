import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from favorite_api import app as favorite_app

app = favorite_app

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源，生产环境应限制为特定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    # 在8003端口运行服务
    #uvicorn.run(app, host="localhost", port=8003, log_level="info")
    uvicorn.run(app, host="172.20.10.4", port=8003, log_level="info")