import http.server
import socketserver
import os
import webbrowser
import threading

# 设置服务器端口
PORT = 8080

# 获取当前文件所在目录
web_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(web_dir)

# 创建服务器
Handler = http.server.SimpleHTTPRequestHandler
with socketserver.TCPServer(('', PORT), Handler) as httpd:
    print(f"网页服务器已启动在 http://localhost:{PORT}")
    print("请在浏览器中打开上述地址查看智能停车助手网页")
    print("按Ctrl+C停止服务器")

    # 自动打开浏览器
    def open_browser():
        webbrowser.open_new(f'http://localhost:{PORT}')

    threading.Thread(target=open_browser).start()

    # 启动服务器
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("服务器已停止")