#!/usr/bin/env python
# -*- coding: utf-8 -*-

from flask import Flask, render_template, send_from_directory
import webbrowser
import threading
import time
import sys
import os

app = Flask(__name__, static_folder='.', static_url_path='')

@app.route('/')
def index():
    # 渲染HTML文件
    return render_template('水星爱情卡片.html')

@app.route('/PIC/<path:filename>')
def serve_pic(filename):
    # 提供PIC目录下的图片文件
    return send_from_directory('PIC', filename)

def open_browser():
    """延迟几秒后打开浏览器"""
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:5000')

if __name__ == '__main__':
    print("启动水星爱情卡片服务器...")
    print("服务器地址: http://127.0.0.1:5000")
    print("按 Ctrl+C 停止服务器")
    
    # 在新线程中打开浏览器
    threading.Thread(target=open_browser, daemon=True).start()
    
    # 启动Flask应用，设置debug=False以避免重新加载问题
    app.run(debug=False, host='0.0.0.0', port=5000)