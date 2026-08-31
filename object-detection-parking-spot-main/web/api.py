import os
import smtplib
import random
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Optional
from dotenv import load_dotenv
import uvicorn

# 加载环境变量
load_dotenv()

# 创建FastAPI应用
app = FastAPI()

# 允许跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源，生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 存储验证码信息 {email: (code, expire_time)}
verification_codes: Dict[str, tuple[str, float]] = {}

# 邮箱配置
EMAIL_HOST = os.getenv("EMAIL_HOST")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_FROM = os.getenv("EMAIL_FROM", EMAIL_USER)

# 定义请求模型
class SendCodeRequest(BaseModel):
    email: str

class VerifyCodeRequest(BaseModel):
    email: str
    code: str

# 生成随机验证码
def generate_verification_code(length: int = 6) -> str:
    """生成指定长度的随机数字验证码"""
    return ''.join(random.choices('0123456789', k=length))

# 发送邮件函数
def send_email(to_email: str, subject: str, content: str) -> bool:
    """
    发送邮件
    :param to_email: 收件人邮箱
    :param subject: 邮件主题
    :param content: 邮件内容
    :return: 是否发送成功
    """
    if not all([EMAIL_HOST, EMAIL_PORT, EMAIL_USER, EMAIL_PASSWORD]):
        raise HTTPException(status_code=500, detail="邮箱配置不完整")

    try:
        # 创建邮件对象
        msg = MIMEMultipart()
        msg['From'] = EMAIL_FROM
        msg['To'] = to_email
        msg['Subject'] = subject

        # 添加邮件内容
        msg.attach(MIMEText(content, 'plain', 'utf-8'))

        # 连接邮箱服务器并发送邮件
        server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT)
        
        # 根据邮箱提供商和端口选择是否启用加密
        if EMAIL_PORT == 465:
            # 使用SSL加密
            server = smtplib.SMTP_SSL(EMAIL_HOST, EMAIL_PORT)
        elif EMAIL_PORT == 587:
            # 使用TLS加密
            server.starttls()
        # 对于端口25，通常不需要启用加密

        server.login(EMAIL_USER, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()

        return True
    except Exception as e:
        print(f"发送邮件失败: {str(e)}")
        # 提供更具体的错误信息
        if 'no permission' in str(e).lower():
            raise HTTPException(status_code=500, detail="发送邮件失败: 邮箱权限不足，请检查是否已开启SMTP服务并使用正确的授权码")
        elif 'authentication failed' in str(e).lower():
            raise HTTPException(status_code=500, detail="发送邮件失败: 认证失败，请检查邮箱账号和密码/授权码是否正确")
        else:
            raise HTTPException(status_code=500, detail=f"发送邮件失败: {str(e)}")
        return False

# 发送验证码API
@app.post("/api/send-code")
async def send_verification_code(request: SendCodeRequest):
    """发送验证码到指定邮箱"""
    email = request.email

    # 验证邮箱格式
    import re
    if not re.match(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", email):
        raise HTTPException(status_code=400, detail="无效的邮箱格式")

    # 生成验证码
    code = generate_verification_code()
    expire_time = time.time() + 300  # 5分钟后过期

    # 存储验证码
    verification_codes[email] = (code, expire_time)

    # 发送邮件
    subject = "停车助手 - 邮箱验证码"
    content = f"您的验证码是: {code}，有效期5分钟。请勿泄露给他人。"

    try:
        if send_email(email, subject, content):
            return {"message": "验证码已发送到您的邮箱，请查收", "email": email}
        else:
            # 如果发送失败，从存储中删除验证码
            if email in verification_codes:
                del verification_codes[email]
            raise HTTPException(status_code=500, detail="发送验证码失败，请检查邮箱配置")
    except HTTPException as e:
        # 处理已知的HTTP异常
        if email in verification_codes:
            del verification_codes[email]
        raise e
    except Exception as e:
        # 处理其他未知异常
        if email in verification_codes:
            del verification_codes[email]
        print(f"发送验证码异常: {str(e)}")
        raise HTTPException(status_code=500, detail=f"发送验证码失败: {str(e)}")

    
# 验证验证码API
@app.post("/api/verify-code")
async def verify_verification_code(request: VerifyCodeRequest):
    """验证邮箱验证码"""
    email = request.email
    code = request.code

    # 检查验证码是否存在
    if email not in verification_codes:
        raise HTTPException(status_code=400, detail="验证码不存在或已过期")

    stored_code, expire_time = verification_codes[email]

    # 检查验证码是否过期
    if time.time() > expire_time:
        del verification_codes[email]
        raise HTTPException(status_code=400, detail="验证码已过期，请重新获取")

    # 检查验证码是否匹配
    if code != stored_code:
        raise HTTPException(status_code=400, detail="验证码不正确")

    # 验证成功，删除验证码
    del verification_codes[email]

    return {"success": True, "message": "验证码验证成功"}

# 启动服务器
if __name__ == "__main__":
    #uvicorn.run(app, host="localhost", port=8000)
    uvicorn.run(app, host="172.20.10.4", port=8000)

