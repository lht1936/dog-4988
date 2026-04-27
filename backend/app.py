from flask import Flask, jsonify, request
from flask_cors import CORS
from etf_data import ETFDataFetcher
from datetime import datetime
import threading
import time

app = Flask(__name__)
CORS(app)

fetcher = ETFDataFetcher()
cached_etf_data = []
cache_update_time = None
cache_lock = threading.Lock()

def update_cache():
    global cached_etf_data, cache_update_time
    with cache_lock:
        print(f"[{datetime.now()}] 开始更新ETF数据缓存...")
        cached_etf_data = fetcher.get_top_premium_etfs(10)
        cache_update_time = datetime.now()
        print(f"[{datetime.now()}] ETF数据缓存更新完成，共 {len(cached_etf_data)} 条数据")

def scheduled_update():
    while True:
        update_cache()
        time.sleep(300)

@app.route('/api/etf/top', methods=['GET'])
def get_top_etfs():
    global cached_etf_data, cache_update_time
    
    if not cached_etf_data:
        update_cache()
    
    return jsonify({
        'success': True,
        'data': cached_etf_data,
        'update_time': cache_update_time.strftime('%Y-%m-%d %H:%M:%S') if cache_update_time else None,
        'count': len(cached_etf_data)
    })

@app.route('/api/etf/historical/<code>', methods=['GET'])
def get_historical_data(code):
    days = request.args.get('days', 7, type=int)
    
    historical_data = fetcher.get_historical_premium(code, days)
    
    return jsonify({
        'success': True,
        'data': historical_data,
        'code': code,
        'days': days,
        'count': len(historical_data)
    })

@app.route('/api/etf/refresh', methods=['POST'])
def refresh_data():
    update_cache()
    return jsonify({
        'success': True,
        'message': '数据刷新成功',
        'update_time': cache_update_time.strftime('%Y-%m-%d %H:%M:%S') if cache_update_time else None
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'success': True,
        'status': 'healthy',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })

if __name__ == '__main__':
    print("启动ETF数据服务...")
    print("正在初始化数据缓存...")
    update_cache()
    
    update_thread = threading.Thread(target=scheduled_update, daemon=True)
    update_thread.start()
    
    print(f"服务启动成功，访问 http://localhost:5001/api/etf/top 查看数据")
    app.run(host='0.0.0.0', port=5001, debug=False)
