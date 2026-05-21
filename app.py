from flask import Flask, request, Response, send_file
import requests
import os

app = Flask(__name__)

# Proxy target
IPTV_BASE = "https://103.112.63.114:8880"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
    'Accept': '*/*',
}

@app.route('/')
def index():
    return send_file('index.html')

@app.route('/proxy')
def proxy():
    url = request.args.get('url')
    if not url:
        return 'URL required', 400
    
    try:
        r = requests.get(url, headers=HEADERS, stream=True, timeout=15, verify=False)
        
        def generate():
            for chunk in r.iter_content(chunk_size=8192):
                yield chunk
        
        response = Response(
            generate(),
            status=r.status_code,
            content_type=r.headers.get('Content-Type', 'application/octet-stream')
        )
        response.headers['Access-Control-Allow-Origin'] = '*'
        response.headers['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = '*'
        return response
    except Exception as e:
        return str(e), 500

@app.route('/stream')
def stream():
    """M3U8 stream proxy"""
    url = request.args.get('url')
    if not url:
        return 'URL required', 400
    
    try:
        r = requests.get(url, headers=HEADERS, timeout=15, verify=False)
        content = r.text
        
        # Rewrite relative URLs in m3u8
        base_url = url.rsplit('/', 1)[0] + '/'
        lines = []
        for line in content.split('\n'):
            line = line.strip()
            if line and not line.startswith('#') and not line.startswith('http'):
                line = f'/stream?url={requests.utils.quote(base_url + line)}'
            elif line and not line.startswith('#') and line.startswith('http'):
                line = f'/stream?url={requests.utils.quote(line)}'
            lines.append(line)
        
        response = Response('\n'.join(lines), content_type='application/vnd.apple.mpegurl')
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response
    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
