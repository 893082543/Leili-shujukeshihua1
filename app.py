from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from datetime import datetime, timedelta
import json
import pandas as pd
import warnings
import os

# 忽略类型相关的警告
warnings.filterwarnings("ignore", message=".*TypingOnly.*")

try:
    from data_service import DataService
    from chart_service import ChartService
except ImportError as e:
    print(f"导入错误: {e}")
    # 如果导入失败，尝试直接定义必要的类
    class DataService:
        def __init__(self):
            pass
        
        def get_cleaned_sales_details(self, start_date, end_date):
            return pd.DataFrame()
        
        def get_cleaned_orders(self, start_date, end_date):
            return pd.DataFrame()

    class ChartService:
        def __init__(self):
            pass

app = Flask(__name__)
# 添加静态文件路由
@app.route('/')
def serve_frontend():
    return render_template('index.html')

app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here-change-this-in-production')

# 配置密码（在实际生产环境中应该使用环境变量或配置文件）
VALID_USERNAME = "admin"
VALID_PASSWORD = "lvnonghe123"  

def login_required(f):
    """登录验证装饰器"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# 初始化服务
def initialize_services():
    try:
        data_service = DataService()
        chart_service = ChartService()
        return data_service, chart_service
    except Exception as e:
        print(f"服务初始化失败: {e}")
        return DataService(), ChartService()

# 在应用启动时初始化
data_service, chart_service = initialize_services()

@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    # 如果已经登录，直接跳转到首页
    if session.get('logged_in'):
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == VALID_USERNAME and password == VALID_PASSWORD:
            session['logged_in'] = True
            session.permanent = False  # 设置session为非永久
            # 明确设置session生命周期
            app.permanent_session_lifetime = timedelta(minutes=10)  # 10分钟过期
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='用户名或密码错误')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """退出登录"""
    session.pop('logged_in', None)
    return redirect(url_for('login'))

@app.route('/')
def index():
    """首页 - 如果未登录会重定向到登录页面"""
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('index.html')


@app.route('/api/analyze', methods=['POST'])
def analyze_data():
    """数据分析API"""
    # 检查登录状态
    if not session.get('logged_in'):
        return jsonify({'error': '未登录'}), 401
    
    global data_service, chart_service

    try:
        data = request.get_json()
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        analysis_type = data.get('analysis_type')
        
        if not all([start_date, end_date, analysis_type]):
            return jsonify({'error': '缺少必要参数'}), 400
        
        result = {}
        
        if analysis_type == 'overall_trend':
            # 整体销售趋势
            monthly_data = data_service.get_monthly_sales_trend(start_date, end_date)
            chart, analysis = chart_service.create_monthly_sales_trend_chart(monthly_data)
            result = {
                'chart': chart,
                'analysis': analysis,
                'type': 'single_chart'
            }
        
        elif analysis_type == 'monthly_champion_dealer':
            # 月度销冠经销商
            champion_data = data_service.get_monthly_dealer_champions(start_date, end_date)
            chart, analysis = chart_service.create_monthly_dealer_champions_chart(champion_data)
            result = {
                'chart': chart,
                'analysis': analysis,
                'type': 'single_chart',
                'table_data': champion_data.to_dict('records') if not champion_data.empty else []
            }
        
        elif analysis_type == 'dealer_sales_details':
            # 经销商销售明细
            dealer_data = data_service.get_dealer_sales_details(start_date, end_date)
            chart, analysis = chart_service.create_dealer_sales_details_chart(dealer_data)
            result = {
                'chart': chart,
                'analysis': analysis,
                'type': 'single_chart',
                'table_data': dealer_data.to_dict('records') if not dealer_data.empty else []
            }
        
        elif analysis_type == 'top_dealers_trend':
            # 前五名经销商趋势
            dealer_trends = data_service.get_top_dealers_monthly_trend(start_date, end_date)
            charts_data, analysis = chart_service.create_top_dealers_trend_charts(dealer_trends)
            result = {
                'charts': charts_data,
                'analysis': analysis,
                'type': 'multiple_charts'
            }
        
        elif analysis_type == 'dealer_product_composition':
            # 经销商产品组成
            dealer_compositions = data_service.get_top_dealers_product_composition(start_date, end_date)
            charts_data, analysis = chart_service.create_dealer_product_composition_charts(dealer_compositions)
            result = {
                'charts': charts_data,
                'analysis': analysis,
                'type': 'multiple_charts'
            }
        
        # ========== 新增的产品分析角度 ==========
        elif analysis_type == 'product_sales_details':
            # 产品销售明细
            product_data = data_service.get_product_sales_details(start_date, end_date)
            chart, analysis = chart_service.create_product_sales_details_chart(product_data)
            result = {
                'chart': chart,
                'analysis': analysis,
                'type': 'single_chart',
                'table_data': product_data.to_dict('records') if not product_data.empty else []
            }
        
        elif analysis_type == 'monthly_champion_product':
            # 月度销冠产品
            champion_product_data = data_service.get_monthly_product_champions(start_date, end_date)
            chart, analysis = chart_service.create_monthly_product_champions_chart(champion_product_data)
            result = {
                'chart': chart,
                'analysis': analysis,
                'type': 'single_chart',
                'table_data': champion_product_data.to_dict('records') if not champion_product_data.empty else []
            }
        
        elif analysis_type == 'top_products_trend':
            # 前五名产品趋势
            product_trends = data_service.get_top_products_monthly_trend(start_date, end_date)
            charts_data, analysis = chart_service.create_top_products_trend_charts(product_trends)
            result = {
                'charts': charts_data,
                'analysis': analysis,
                'type': 'multiple_charts'
            }
        # ========== 新增结束 ==========
        else:
            return jsonify({'error': '未知的分析类型'}), 400
        
        return jsonify(result)
    
    except Exception as e:
        print(f"分析错误: {e}")
        return jsonify({'error': f'分析失败: {str(e)}'}), 500

# 添加一个健康检查路由
@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy', 'message': '服务正常运行'})

if __name__ == '__main__':
    # 确保 templates 目录存在
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    print("=" * 50)
    print("应用启动信息:")
    print(f"登录地址: http://localhost:5000/login")
    print(f"用户名: {VALID_USERNAME}")
    print(f"密码: {VALID_PASSWORD}")
    print("=" * 50)
    
    # 获取 Render 提供的端口，本地默认为 5000
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port, use_reloader=False)

    