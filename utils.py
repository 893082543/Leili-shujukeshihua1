import pymysql
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 非交互式后端
import seaborn as sns
import numpy as np
from datetime import datetime, timedelta
import io
import base64
import os
import warnings
warnings.filterwarnings("ignore")

plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

class DatabaseConnector:
    def __init__(self):
        # 请根据您的实际数据库配置修改这里
# 修改 utils.py 中的 DatabaseConnector 类
        self.config = {
        'host': os.environ.get('DB_HOST', 'localhost'),
        'user': os.environ.get('DB_USER', 'root'),
        'password': os.environ.get('DB_PASSWORD', ''),
        'database': os.environ.get('DB_NAME', 'lvnonghe'),
        'charset': 'utf8mb4',
        'port': int(os.environ.get('DB_PORT', 3306))
        }
    
    def get_connection(self):
        try:
            conn = pymysql.connect(**self.config)
            print("数据库连接成功")
            return conn
        except Exception as e:
            print(f"数据库连接失败: {e}")
            return None
    
    def query_to_dataframe(self, query, params=None):
        conn = self.get_connection()
        if conn is None:
            print("无法建立数据库连接")
            return pd.DataFrame()
            
        try:
            df = pd.read_sql(query, conn, params=params)
            print(f"查询成功，返回 {len(df)} 行数据")
            return df
        except Exception as e:
            print(f"查询失败: {e}")
            return pd.DataFrame()
        finally:
            conn.close()

# 其他工具函数保持不变...
def convert_symbols_to_english(text):
    """将中文符号转换为英文符号"""
    if not isinstance(text, str):
        return text
    
    # 中文符号到英文符号的映射
    symbol_map = {
        '，': ',', '。': '.', '；': ';', '：': ':', '！': '!', 
        '？': '?', '（': '(', '）': ')', '【': '[', '】': ']',
        '"': '"', '＂': '"', '＇': "'", '《': '<', '》': '>'
    }
    
    for chinese, english in symbol_map.items():
        text = text.replace(chinese, english)
    
    return text

def categorize_product_name(name):
    """根据规则对商品名称进行分类"""
    if not isinstance(name, str):
        return '其他'
    
    name = convert_symbols_to_english(name)
    
    # 聚类规则（简化版）
    if '15-10-15' in name and '海聚收' in name and '多葆' in name and '呼吸基' in name:
            return '雷力底肥套餐海聚收(15-10-15)40kg+多葆40kg+呼吸基40kg'
    elif '极银双星' in name :
            return '雷力闷棚专用极银双星套餐（套餐）'
    elif '海德丰' in name :
            return '雷力海德丰'
    elif '多葆' in name and '3B' in name:
            return '雷力多葆(3B)'
    elif '海補1号' in name:
            return '雷力海補1号 海藻有机颗粒肥'
    elif '海補2号' in name:
            return '雷力海補2号'
    elif '海補3号' in name:
            return '雷力海補3号'
    elif '呼吸基' in name:
            return '雷力呼吸基 微生物菌剂'
    elif '壮能' in name and '10-6-9' in name:
            return '雷力壮能 10-6-9'
    elif '壮能' in name and '5-5-5' in name:
            return '雷力壮能功能粒3号 5-5-5'
    elif '大美收' in name and '20-20-20+TE' in name:
            return '雷力大美收 20-20-20+TE'
    elif '大美收' in name and '14-6-30+TE' in name:
            return '雷力大美收 14-6-30+TE'
    elif '大美收' in name and '30-10-10+TE' in name:
            return '雷力大美收 30-10-10+TE'
    elif '大美收' in name and '10-40-10+TE' in name:
            return '雷力大美收 10-40-10+TE'
    elif '大美收' in name and '24-16-10+TE' in name:
            return '雷力大美收 24-16-10+TE'
    elif '大美收' in name and '0-51-33' in name:
            return '雷力大美收 0-51-33'
    elif '福道' in name and '10-8-2' in name:
            return '雷力福道 10-8-2'
    elif '金海肥施' in name and '14-6-24' in name:
            return '雷力金海肥施 14-6-24 海藻冲施肥（滴灌版）'
    elif '金海肥施' in name and '18-8-18' in name:
            return '雷力金海肥施 18-8-18 海藻冲施肥（滴灌版）'
    elif '金海肥施' in name and '24-6-14' in name:
            return '雷力金海肥施 24-6-14 海藻冲施肥（滴灌版）'
    elif '海肥施' in name and '10-5-20' in name:
            return '雷力海肥施 10-5-20'
    elif '海肥施' in name and '20-5-10' in name:
            return '雷力海肥施 20-5-10'
    elif '海富源' in name and '5-5-45' in name:    
            return '雷力海富源高钾 5-5-45'
    elif '海聚收' in name and '15-10-15' in name:
            return '雷力海聚收 15-10-15'
    elif '海聚收' in name and '13-7-10' in name:
            return '雷力海聚收 13-7-10'
    elif '海聚收' in name and '17-5-13' in name:
            return '雷力海聚收 17-5-13'
    elif '17-17-17' in name:
            return '雷力海乐速 17-17-17 (绿库8号)'
    elif '海乐速' in name and '18-5-20' in name:
            return '雷力海乐速 18-5-20'
    elif '海乐速' in name and '20-0-5' in name:
            return '雷力海乐速 20-0-5'    
    elif '绿库1号' in name:
            return '雷力绿库1号'
    elif '绿库2号' in name:
            return '雷力绿库2号'
    elif '绿库3号' in name:
            return '雷力绿库3号'
    elif '红栋' in name and '1号' in name:
            return '红栋1号 16-8-16'
    elif '环施丰' in name and '15-5-15' in name:
            return '雷力环施丰 15-5-15 海藻复合肥料'
    elif '环施丰' in name and '29-5-6' in name:
            return '雷力环施丰 29-5-6 '
    elif '富维尔' in name and '4-2-14' in name:
            return '雷力富维尔 4-2-14 '
    elif '壤护生' in name:
            return '壤护生 绿色木霉菌剂'
    elif '上好拌' in name:
            return '上好拌'
    elif '福达' in name:
            return '福达水剂'
    elif '富迪生' in name:
            return '雷力富迪生'
    elif '农友瓒' in name:
            return '雷力农友瓒'
    elif '佰翠' in name:
            return '雷力佰翠'
    elif '佰朋' in name:
            return '雷力佰朋'
    elif '佰新' in name:
            return '雷力佰新'
    elif '风行300' in name:
            return '风行300'
    elif '雷力2000' in name:
            return '雷力2000'
    elif '贵力' in name:
            return '雷力贵力'
    elif '艾源倍甜' in name:
            return '艾源倍甜'
    elif '艾源根旺' in name:
            return '雷力艾源根旺'
    elif '根旺' in name:
            return '雷力根旺'
    elif '海王星' in name:
            return '雷力海王星'
    elif '极可善' in name:
            return '雷力极可善'
    elif '健特' in name:
            return '雷力健特'
    elif '朋友情' in name:
            return '雷力朋友情'
    elif '银护生' in name:
            return '雷力银护生'
    elif '消抗液' in name:
            return '雷力消抗液'
    elif '碧护生' in name:
            return '雷力碧护生'
    elif '建康元' in name:
            return '雷力建康元'
    elif '液钙' in name:                   
            return '雷力液钙'
    elif '佰郎宁' in name:                    
            return '雷力佰郎宁海藻植物精油'
    elif '抑腾' in name:                    
            return '雷力抑腾海藻防冻抗蒸膜'
    else:
            return '其他'
            


def format_currency(amount):
    """格式化金额为xxxx万元（xxxxxx元）形式"""
    if pd.isna(amount) or amount == 0:
        return "0万元（0元）"
    
    wan = amount / 10000
    yuan = amount
    return f"{wan:.2f}万元（{yuan:.0f}元）"

def plot_to_base64():
    """将当前图表转换为base64字符串"""
    img = io.BytesIO()
    plt.savefig(img, format='png', dpi=100, bbox_inches='tight')
    img.seek(0)
    plot_data = base64.b64encode(img.getvalue()).decode()
    plt.close()
    return plot_data













