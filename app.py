from flask import Flask, request, jsonify, send_from_directory
from bs4 import BeautifulSoup
import re
import logging
import requests
# from flask_cors import CORS  # 添加CORS支持，处理跨域请求

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
# CORS(app)  # 启用CORS

def process_content(html_content):
    try:
        logger.info("Processing HTML content")
        soup = BeautifulSoup(html_content, 'html.parser')
        # Extract the title (如果HTML中包含标题)
        h1_tag = soup.find('h1', class_='rich_media_title', id='activity-name')
        title = h1_tag.text.strip() if h1_tag else ""

        # 执行替换操作
        replacements = [
            (r'data-original-style=""', ''),
            (r'data-original-style="null"', ''),
            (r'<p style="margin: 0px 0px 30px;-webkit-tap-highlight-color: transparent;font-size: 17px.*?>',
             '<h2 class="text-ql text-center fw-bold">'),
            (r'<p style="margin: 0px 0px 30px;-webkit-tap-highlight-color: transparent;font-size: 17px;padding: 0px 1px;letter-spacing: 2px;line-height: 26px;color: rgb\(0, 122, 170\);visibility: visible;font-weight: bold;text-align: center;">',
             '<h2 class="text-ql text-center fw-bold">'),
            (r'<p style="margin: 0px 0px 30px;-webkit-tap-highlight-color: transparent;font-size: 15px;padding: 0px 1px;letter-spacing: 2px;line-height: 26px;color: rgb\(0, 122, 170\);font-family: &quot;Microsoft YaHei&quot;;font-style: normal;font-variant-ligatures: normal;font-variant-caps: normal;orphans: 2;text-align: start;text-indent: 0px;text-transform: none;white-space: normal;widows: 2;word-spacing: 0px;-webkit-text-stroke-width: 0px;text-decoration-thickness: initial;text-decoration-style: initial;text-decoration-color: initial;visibility: visible;font-weight: 900;">',
             '<h3 class="text-ql">'),
            (r'<p style="margin: 0px 0px 30px;-webkit-tap-highlight-color: transparent;font-size: 15px;padding: 0px 1px;letter-spacing: 2px;line-height: 26px;color: rgb\(0, 122, 170\);visibility: visible;font-weight: 900;">\n',
             '<h3 class="text-ql">'),
            (r'>\n', '>'),
            (r'<h2 class="text-ql">(.*?)</p>', r'<h2 class="text-ql">\1</h2>'),
            (r'<h3 class="text-ql">(.*?)</p>', r'<h3 class="text-ql">\1</h3>'),
            (r'&nbsp;', ''),
            (r'style=".*?"', ''),
            (r' >', '>'),
            (r'</section>|<section>|<span>|</span>', ''),
            (r'\t', ''),
            (r'<p>(0[1-9]|10)</p>', r'<h2 class="bg-success text-center fw-bold">\1</h2>'),
            (r'<strong>', r'<strong class="text-ql">'),
            (r'<span style="color: rgb\(0, 122, 170\); visibility: visible;"><strong style="visibility: visible;">',
             '<strong b>'),
            (r'</section>|<section>|<span>|</span>|<section >', ''),
            (r'<strong b>', r'<strong class="text-ql">'),
            (r'座图标', '座的图标'),
            (r'摩羯座的图标 ', '♑ '),
            (r'射手座的图标 ', '♐ '),
            (r'天蝎座的图标 ', '♏ '),
            (r'天秤座的图标 ', '♎ '),
            (r'处女座的图标 ', '♍ '),
            (r'狮子座的图标 ', '♌ '),
            (r'巨蟹座的图标 ', '♋ '),
            (r'双子座的图标 ', '♊ '),
            (r'白羊座的图标 ', '♈ '),
            (r'金牛座的图标 ', '♉ '),
            (r'双鱼座的图标 ', '♓ '),
            (r'水瓶座的图标 ', '♒ '),
            (r'<em>', r'<em class="text-center">'),
            (r'â€™', "'"),
            (r'星图', '星盘'),
            (r'產', '产'),
            (r'週', '周'),
            (r'偽', '伪'),
            (r'鬆', '松'),
            (r'係', '系'),
            (r'\d{2}:\d{2}', ''),
            (r"style='[^']*'", ""),
            (r'出生图', '出生星盘'),
            (r'<strong class="text-ql">推荐文章</strong>.*$', ''),
            (r'<section data-role="outer" label="edit by 135editor"><section data-role="paragraph"><p>加微信领取当月免费资料.*', ''),
            (r'<span leaf="" style="visibility: visible;">', ''),
            (r'</span>', ''),
            (r'<span leaf="">', ''),
            (r'</section>', ''),
            (r'</section>', ''),
            (r'</section>', ''),

            (r'<section[^>]*>', ''),
        ]

        content = html_content
        for pattern, replacement in replacements:
            content = re.sub(pattern, replacement, content)

        return content

    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return f"Unexpected error: {str(e)}"

@app.route('/')
def index():
    return "<h1>欢迎访问水星爱情卡片</h1><p>请访问 <a href='/mercury-card'>水星爱情卡片</a> 查看内容</p>"
@app.route('/xz')
def xz():
    return send_from_directory('static', 'xz.htm')
@app.route('/wz')
def wz():
    return send_from_directory('static', 'gzhwz.html')

@app.route('/PIC/<path:filename>')
def serve_pic(filename):
    # 提供PIC目录下的图片文件
    return send_from_directory('PIC', filename)

@app.route('/mercury-card')
def mercury_card():
    return send_from_directory('templates', '水星爱情卡片.html')

@app.route('/api/process', methods=['POST'])
def process():
    try:
        data = request.get_json()
        if not data or 'content' not in data:
            return jsonify({'error': 'No content provided'}), 400

        html_content = data['content']
        processed_content = process_content(html_content)
        
        return jsonify({'result': processed_content})

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/proxy')
def proxy():
    try:
        url = request.args.get('url')
        if not url:
            return jsonify({'error': 'No URL provided'}), 400

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # 如果请求失败，则引发HTTPError
        
        return response.text

    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching URL: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("启动水星爱情卡片服务器...")
    print("服务器地址: http://127.0.0.1:9000")
    print("访问水星爱情卡片: http://127.0.0.1:9000/mercury-card")
    print("按 Ctrl+C 停止服务器")
    app.run(host='0.0.0.0', port=9000, debug=True)