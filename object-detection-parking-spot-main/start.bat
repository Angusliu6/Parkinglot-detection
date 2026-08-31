@echo off

REM 安装依赖
pip install -r requirements.txt

REM 启动后端API服务器
start cmd /k "cd web && python api.py"

REM 等待后端服务器启动
ping -n 3 127.0.0.1 > nul

REM 启动前端服务器
start cmd /k "python web\run_server.py"

REM 打开浏览器
start http://localhost:8080/login.html

REM 提示用户配置邮箱
echo 请确保已在.env文件中配置正确的邮箱信息！
pause