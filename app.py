# File: app.py
import streamlit as st

import pandas as pd
import numpy as np
from modules import data_loader, processing, models_econs, models_ml, visuals, financial_health, investment_advisor, health_report
from modules.openai_explainer import get_ai_explanation, get_bank_overview
from linearmodels.panel import compare
import json
import streamlit.components.v1 as components
import plotly.graph_objects as go
import warnings
from modules import ai_chatbot
#warnings.simplefilter('ignore')
warnings.filterwarnings("ignore") 
# st.set_option('deprecation.showPyplotGlobalUse', False)

# === DANH SÁCH ẢNH NỀN CHO SLIDESHOW ===
BANK_BACKGROUND_IMAGES = [
    "https://s-vnba-cdn.aicms.vn/vnba-media/25/9/5/abbank_68ba4dee39065.jpg",
    "https://acb.com.vn/acbwebsite/media/Logo%20acb%2023072024.jpg",
    "https://baca-bank.vn/PublishingImages/Tin%20t%E1%BB%A9c/%E1%BA%A2nh%20n%E1%BB%99i%20dung/BacABank_6%20Trang%20Tien.jpeg",
    "https://nqs.1cdn.vn/2024/12/14/mastercdn.kinhtechungkhoan.vn-stores-news_dataimages-2024-122024-14-16-_screenshot-2024-12-14-at-16-compressed20241214165401.jpg",
    "https://i.ex-cdn.com/nhadautu.vn/files/news/2025/10/09/ctg-ava-2119.png",
    "https://dnsg.1cdn.vn/2024/10/16/eib.jpg",
    "https://media.kinhdoanhvaphattrien.vn/files/gidang50/2024/05/20/664b09ed62729.png",
    "https://kienlongbank.com/Data/Sites/1/News/165/tong-quan-kienlongbank.png",
    "https://lpbank.com.vn/api/content-file/uploads/2024/07/TOA-NHA-LPB-TOWER-BAN-DEM-BAI-2-1024x767.jpg",
    "https://s-vnba-cdn.aicms.vn/vnba-media/24/2/19/2024_65d2cd6b51af4.jpg",
    "https://suckhoedoisong.qltns.mediacdn.vn/324455921873985536/2025/10/15/ngan-hang-msb-11-5568atqe-1760531115280595489436.jpg",
    "https://thumbs.dreamstime.com/b/national-australia-bank-nab-logo-38413206.jpg",
    "https://i.ex-cdn.com/nhadautu.vn/files/content/2022/01/21/ncb-1579254922-600x400-1625738917-1104.jpg",
    "https://webocb-api.ocb.com.vn/Resources/Images/20240130181518_ocb-tang-von-dieu-le-len-20548-ty-lai-truoc-thue-tang-truong-191-144616538.jpg",
    "https://dn.baophapluat.vn/images/upload/nhanpham/11042025/pgb-3_93518.png",
    "https://image.tinnhanhchungkhoan.vn/w660/Uploaded/2025/bpcgdqvp/2021_03_16/saigonbank-4598.jpg",
    "https://s-aicmscdn.nhipsongkinhdoanh.vn/nskd-media/24/10/15/a1-18484310_670ddd0dc468d.jpg",
    "https://image.tinnhanhchungkhoan.vn/w660/Uploaded/2025/pwvolcvo/2025_10_28/seabank-1-4475-6209.jpg",
    "https://antt.mediacdn.vn/thumb_w/640/83577812655439872/2025/5/26/bien-dong-nhan-su-tai-sacombank-antt-174827792857416363701.png",
    "https://extgw.dsc.com.vn/eback/uploads/cach_mua_co_phieu_tcb_2ae3b6e248.jpg",
    "https://cdn.tienphong.vn/images/a6bf4f60924201126af6849ca45a39802c9ca352dee8f30f3394d3647f791c2d7edc872c7dc8fbe5ae15cfb8fd49607e7c9c9f072e079685ce44a63fed9bd491195c5fe6d520984eb09ce86f9b1c1fbb/ngan-hang-tpbank-1515480-6469.jpg",
    "https://cafefcdn.com/203337114487263232/2025/7/12/vab-1752286988173408528302-1752291879765-1752291880046772551941.png",
    "https://image.vietstock.vn/2023/07/28/vbb-giao-dich-2_1146901.jpg",
    "https://media.baovanhoa.vn/zoom/1000/Uploaded/ngoctrung/2025_01_16/vcb_BWOK.jpg",
    "https://dddn.1cdn.vn/thumbs/1200x630/2024/07/29/diendandoanhnghiep.vn-media-uploaded-410-2024-07-29-_vib-logo.jpg",
    "https://wikiland.vn/wp-content/uploads/ngan-hang/vpbank/vpbank.jpg"
]

BANK_FULL_NAMES = {
    'VCB': 'Ngân hàng TMCP Ngoại thương Việt Nam',
    'BID': 'Ngân hàng TMCP Đầu tư và Phát triển Việt Nam',
    'CTG': 'Ngân hàng TMCP Công Thương Việt Nam',
    'TCB': 'Ngân hàng TMCP Kỹ Thương Việt Nam',
    'MBB': 'Ngân hàng TMCP Quân Đội',
    'VPB': 'Ngân hàng TMCP Việt Nam Thịnh Vượng',
    'ACB': 'Ngân hàng TMCP Á Châu',
    'HDB': 'Ngân hàng TMCP Phát triển Thành phố Hồ Chí Minh',
    'SSB': 'Ngân hàng TMCP Đông Nam Á',
    'SHB': 'Ngân hàng TMCP Sài Gòn - Hà Nội',
    'VIB': 'Ngân hàng TMCP Quốc Tế Việt Nam',
    'LPB': 'Ngân hàng TMCP Lộc Phát Việt Nam',
    'EIB': 'Ngân hàng TMCP Xuất Nhập khẩu Việt Nam',
    'STB': 'Ngân hàng TMCP Sài Gòn Thương Tín',
    'TPB': 'Ngân hàng TMCP Tiên Phong',
    'OCB': 'Ngân hàng TMCP Phương Đông',
    'MSB': 'Ngân hàng TMCP Hàng Hải Việt Nam',
    'VBB': 'Ngân hàng TMCP Việt Nam Thương Tín',
    'BAB': 'Ngân hàng TMCP Bắc Á',
    'ABB': 'Ngân hàng TMCP An Bình',
    'NAB': 'Ngân hàng TMCP Nam Á',
    'PGB': 'Ngân hàng TMCP Thịnh vượng và Phát triển Toàn cầu',
    'BVB': 'Ngân hàng TMCP Bản Việt',
    'KLB': 'Ngân hàng TMCP Kiên Long',
    'SGB': 'Ngân hàng TMCP Sài Gòn Công Thương',
    'NVB': 'Ngân hàng TMCP Quốc Dân',
    'VAB': 'Ngân hàng TMCP Việt Á'
}

# -----------------------------------------------------------------------------
# CẤU HÌNH TRANG
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="BAP - Banking Analytics Platform",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# CUSTOM CSS - BANKING EXECUTIVE DESIGN (MERGED)
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Inter:wght@300;400;500;600;700&display=swap');

    :root {
        --primary-navy: #0A2540;
        --primary-gold: #D4AF37;
        --accent-emerald: #10A37F;
        --bg-cream: #FAF9F6;
        --text-charcoal: #1A1A1A;
        --border-silver: #C0C0C0;
        --card-white: #FFFFFF;
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', sans-serif;
        background: linear-gradient(135deg, #FAF9F6 0%, #F5F3EF 100%) !important;
        color: var(--text-charcoal) !important;
    }

    .main .block-container {
        padding: 3rem 2rem;
        max-width: 1600px;
    }

    h1 {
        font-family: 'Playfair Display', serif !important;
        font-size: 3.5rem !important;
        font-weight: 900 !important;
        color: var(--primary-navy) !important;
        letter-spacing: -1px;
        margin-bottom: 0.5rem !important;
    }

    /* (GIỮ LẠI TỪ FILE MỚI) SỬA LỖI: Căn chỉnh lại h2 để icon hiển thị */
    [data-testid="stSubheader"] {
        display: flex; /* Dùng flex để căn chỉnh tiêu đề và icon */
        align-items: center;
        font-family: 'Playfair Display', serif !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
        color: var(--primary-navy) !important;
        border-left: 4px solid var(--primary-gold);
        padding-left: 1rem;
        margin: 2.5rem 0 1.5rem 0 !important;
    }
    
    /* (GIỮ LẠI TỪ FILE MỚI) Đoạn này giữ nguyên icon ở vị trí đúng */
    [data-testid="stSubheader"] [data-testid="stTooltipIcon"] {
        display: inline-block;
        margin-left: 10px;
        color: #666 !important;
        opacity: 0.7;
        transition: all 0.3s ease;
    }

    [data-testid="stSubheader"] [data-testid="stTooltipIcon"]:hover {
        opacity: 1;
        color: var(--primary-navy) !important;
    }

    h3 {
        font-family: 'Inter', sans-serif !important;
        font-size: 1.25rem !important;
        font-weight: 700 !important;
        color: var(--primary-navy) !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, var(--primary-navy) 0%, #1a3a52 100%);
        box-shadow: 4px 0 20px rgba(0,0,0,0.15);
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] h1 {
        background: var(--primary-gold);
        color: var(--primary-navy) !important;
        padding: 1.5rem 1rem;
        margin: -1rem -1rem 2rem -1rem;
        text-align: center;
        font-size: 1.5rem !important;
        box-shadow: 0 4px 10px rgba(0,0,0,0.3);
    }

    [data-testid="stSidebar"] label {
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .executive-card {
        background: var(--card-white);
        border: 1px solid var(--border-silver);
        border-top: 4px solid var(--primary-gold);
        border-radius: 15px;
        padding: 2rem;
        box-shadow: 0 6px 20px rgba(0,0,0,0.08);
        margin-bottom: 2rem;
        transition: all 0.3s ease;
    }

    .executive-card:hover {
        box-shadow: 0 10px 35px rgba(0,0,0,0.12);
        transform: translateY(-3px);
    }

    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #FFFFFF 0%, #F8F9FA 100%);
        border: 2px solid var(--primary-gold);
        border-radius: 12px;
        padding: 1.5rem 1.25rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        transition: all 0.3s ease;
    }

    [data-testid="stMetric"]:hover {
        border-color: var(--primary-navy);
        box-shadow: 0 6px 20px rgba(10, 37, 64, 0.15);
        transform: scale(1.02);
    }

    [data-testid="stMetricValue"] {
        font-family: 'Playfair Display', serif !important;
        font-size: 2.25rem !important;
        font-weight: 900 !important;
        color: var(--primary-navy) !important;
    }

    /* (GIỮ LẠI TỪ FILE MỚI) SỬA LỖI: Căn chỉnh lại stMetricLabel để icon hiển thị */
    [data-testid="stMetricLabel"] {
        font-size: 0.75rem !important;
        font-weight: 700 !important;
        color: #666 !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
        
        /* Thêm các thuộc tính flex này */
        display: flex; 
        align-items: center;
    }

    [data-testid="stMetricLabel"] > div {
        display: inline; 
    }

    /* (GIỮ LẠI TỪ FILE MỚI) Đoạn này giữ nguyên icon ở vị trí đúng */
    [data-testid="stMetricLabel"] [data-testid="stTooltipIcon"] {
        display: inline-block; 
        margin-left: 6px; 
        color: #666 !important; 
        opacity: 0.7;
        transition: all 0.3s ease;
    }

    [data-testid="stMetricLabel"] [data-testid="stTooltipIcon"]:hover {
        opacity: 1;
        color: var(--primary-navy) !important;
    }

    .stButton > button {
        background: linear-gradient(135deg, var(--primary-navy) 0%, #1a3a52 100%);
        color: var(--primary-gold);
        border: 2px solid var(--primary-gold);
        border-radius: 10px;
        padding: 0.75rem 2rem;
        font-weight: 700 !important;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(10, 37, 64, 0.3);
    }

    .stButton > button:hover {
        background: var(--primary-gold);
        color: var(--primary-navy);
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(212, 175, 55, 0.4);
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        background: transparent;
        border-bottom: 3px solid var(--border-silver);
    }

    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border: none;
        padding: 1rem 2rem;
        font-weight: 700;
        font-size: 0.9rem;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 1px;
        transition: all 0.3s ease;
    }

    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(10, 37, 64, 0.05);
        color: var(--primary-navy);
    }

    .stTabs [aria-selected="true"] {
        background: var(--primary-navy);
        color: var(--primary-gold) !important;
        font-weight: 900;
        border-bottom: 4px solid var(--primary-gold);
    }
    
    /* (THAY THẾ stDataFrame bằng style từ file cũ) */
    /* === SELECTBOX === */
    [data-testid="stSelectbox"] > div > div {
        background: var(--card-white) !important;
        border: 2px solid var(--primary-gold) !important;
        border-radius: 10px !important;
        color: var(--primary-navy) !important;
        font-weight: 600 !important;
        box-shadow: 0 3px 10px rgba(0,0,0,0.08) !important;
    }

    [data-testid="stSelectbox"] svg {
        fill: var(--primary-navy) !important;
    }

    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #FFFFFF 0%, #F8F9FA 100%);
        border: 2px solid var(--primary-gold);
        border-radius: 10px;
        font-weight: 700 !important;
        color: var(--primary-navy) !important;
        padding: 1rem 1.5rem;
        transition: all 0.3s ease;
    }

    .streamlit-expanderHeader:hover {
        background: var(--primary-navy);
        color: var(--primary-gold) !important;
        border-color: var(--primary-navy);
    }

    /* Ghi đè Expander bên trong tab chi tiết */
    .stTabs [data-testid="stExpander"] .streamlit-expanderHeader {
        border: none;
        border-radius: 8px;
        background: #F8F9FA;
        border: 1px solid #DEE2E6;
        padding: 0.75rem 1.5rem;
    }
    .stTabs [data-testid="stExpander"] .streamlit-expanderHeader:hover {
        background: #F1F3F5;
        color: var(--primary-navy) !important;
    }

    .stInfo {
        background: #E8F4F8 !important;
        border-left: 5px solid var(--accent-emerald) !important;
        color: var(--text-charcoal) !important;
        font-weight: 500 !important;
        border-radius: 10px;
        padding: 1.25rem !important;
    }

    .stWarning {
        background: #FFF9E6 !important;
        border-left: 5px solid var(--primary-gold) !important;
    }

    .stError {
        background: #FFEBEE !important;
        border-left: 5px solid #DC3545 !important;
    }

    hr {
        margin: 3rem 0;
        border: none;
        height: 3px;
        background: linear-gradient(90deg, transparent, var(--primary-gold), transparent);
    }

    .accent-border-left {
        border-left: 4px solid var(--primary-gold);
        padding-left: 1.5rem;
    }
    
    /* Investment Recommendation Card */
    .investment-card {
        background: linear-gradient(135deg, #FFFFFF 0%, #F8F9FA 100%);
        border: 2px solid var(--primary-gold);
        border-radius: 15px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
    }
    
    .investment-card-buy {
        border-left: 8px solid #10B981;
    }
    
    .investment-card-hold {
        border-left: 8px solid #3B82F6;
    }
    
    .investment-card-avoid {
        border-left: 8px solid #EF4444;
    }
/* Định nghĩa biến màu cao cấp */
    :root {
        /* Navy Blue Palette - Darker & More Elegant */
        --navy-dark: #0B1A2C;
        --navy-main: #162638;
        --navy-light: #1F3347;
        
        /* Gold Palette - Warmer Tones */
        --gold-primary: #D4AF37;
        --gold-light: #F0D678;
        --gold-glow: rgba(212, 175, 55, 0.5);
        
        /* Accent Colors */
        --accent-cyan: #00D4FF;
        --accent-emerald: #10B981;
        
        /* Neutral */
        --white-pure: #FFFFFF;
        --gray-50: #F8FAFC;
        --gray-100: #F1F5F9;
    }

    /* ============================================
       1. SIDEBAR CONTAINER - Gradient & Texture
       ============================================ */
    [data-testid="stSidebar"] {
        /* Premium Navy Blue Gradient with Gold Accent */
        background: 
            linear-gradient(180deg, 
                var(--navy-dark) 0%, 
                var(--navy-main) 50%, 
                var(--navy-light) 100%
            ) !important;
        
        /* Subtle pattern overlay for depth */
        position: relative;
        box-shadow: 4px 0 40px rgba(0, 0, 0, 0.3);
    }

    /* Animated gradient overlay */
    [data-testid="stSidebar"]::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: 
            radial-gradient(
                ellipse at top left,
                rgba(212, 175, 55, 0.08) 0%,
                transparent 50%
            ),
            radial-gradient(
                ellipse at bottom right,
                rgba(0, 212, 255, 0.05) 0%,
                transparent 50%
            );
        pointer-events: none;
        animation: subtle-pulse 8s ease-in-out infinite;
    }

    @keyframes subtle-pulse {
        0%, 100% { opacity: 0.5; }
        50% { opacity: 0.8; }
    }

    /* Decorative side accent line */
    [data-testid="stSidebar"]::after {
        content: '';
        position: absolute;
        top: 0;
        right: 0;
        width: 3px;
        height: 100%;
        background: linear-gradient(
            180deg,
            transparent 0%,
            var(--gold-primary) 30%,
            var(--gold-primary) 70%,
            transparent 100%
        );
        opacity: 0.6;
    }

    /* ============================================
       2. SIDEBAR HEADER - Brand Identity
       ============================================ */
    [data-testid="stSidebar"] h1 {
        /* Luxury gradient background */
        background: linear-gradient(
            135deg,
            var(--gold-primary) 0%,
            var(--gold-light) 50%,
            var(--gold-primary) 100%
        ) !important;
        background-size: 200% auto !important;
        
        color: var(--navy-dark) !important;
        font-family: 'Playfair Display', serif !important;
        font-weight: 900 !important;
        font-size: 1.3rem !important;
        line-height: 1.4 !important;
        
        padding: 1.5rem 1.2rem !important;
        margin: -1rem -1rem 2.5rem -1rem !important;
        text-align: center;
        
        border: none !important;
        border-bottom: 4px solid var(--navy-dark) !important;
        box-shadow: 
            0 8px 32px rgba(212, 175, 55, 0.4),
            inset 0 2px 4px rgba(255, 255, 255, 0.5) !important;
        
        letter-spacing: 1.5px;
        text-transform: uppercase;
        
        animation: shimmer 3s linear infinite;
        position: relative;
        overflow: visible !important;
        display: block !important;
        white-space: normal !important;
        word-wrap: break-word !important;
    }

    /* Shimmer effect for header */
    [data-testid="stSidebar"] h1::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 50%;
        height: 100%;
        background: linear-gradient(
            90deg,
            transparent,
            rgba(255, 255, 255, 0.3),
            transparent
        );
        animation: slide 3s infinite;
    }

    @keyframes shimmer {
        0%, 100% { background-position: 0% center; }
        50% { background-position: 200% center; }
    }

    @keyframes slide {
        0% { left: -100%; }
        100% { left: 200%; }
    }

    /* ============================================
       3. SECTION DIVIDERS - Luxury Separators
       ============================================ */
    .sidebar-section-title {
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.75rem !important;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        color: var(--gold-light) !important;
        
        margin: 2rem 0 1rem 0;
        padding: 0.5rem 1rem;
        
        background: rgba(212, 175, 55, 0.1);
        border-left: 4px solid var(--gold-primary);
        border-radius: 0 8px 8px 0;
        
        box-shadow: 0 2px 8px rgba(212, 175, 55, 0.2);
        
        position: relative;
    }

    .sidebar-section-title::after {
        content: '';
        position: absolute;
        right: 1rem;
        top: 50%;
        transform: translateY(-50%);
        width: 20px;
        height: 2px;
        background: var(--gold-primary);
    }

    /* ============================================
       4. LABELS - Elegant Typography
       ============================================ */
    [data-testid="stSidebar"] label {
        color: var(--gold-light) !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 0.75rem !important;
        
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
        
        /* Fix text bị khuất */
        display: block !important;
        overflow: visible !important;
        white-space: normal !important;
        line-height: 1.5 !important;
        padding: 0.5rem 0 !important;
    }

    /* ============================================
       5. SELECTBOX - Premium Input Design
       ============================================ */
    [data-testid="stSidebar"] [data-testid="stSelectbox"] {
        margin-top: 0.5rem !important;
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
        /* Glass morphism effect */
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(10px) !important;
        
        border: 2px solid rgba(212, 175, 55, 0.3) !important;
        border-radius: 12px !important;
        
        padding: 0.9rem 1.3rem !important;
        min-height: 3.5rem !important;
        height: auto !important;
        
        color: var(--white-pure) !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        
        /* Premium shadows */
        box-shadow: 
            inset 0 2px 8px rgba(0, 0, 0, 0.4),
            0 4px 16px rgba(212, 175, 55, 0.15) !important;
        
        transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
        position: relative;
        overflow: visible !important;
        
        /* Fix text bị khuất trong selectbox */
        white-space: normal !important;
        line-height: 1.4 !important;
        word-wrap: break-word !important;
    }

    /* Animated border glow */
    [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div::before {
        content: '';
        position: absolute;
        top: -2px;
        left: -2px;
        right: -2px;
        bottom: -2px;
        background: linear-gradient(
            45deg,
            transparent,
            var(--gold-primary),
            transparent
        );
        border-radius: 12px;
        opacity: 0;
        transition: opacity 0.4s;
        z-index: -1;
    }

    /* HOVER State - Luxury Glow */
    [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div:hover,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div:focus-within {
        border-color: var(--gold-primary) !important;
        background: rgba(212, 175, 55, 0.08) !important;
        
        box-shadow: 
            0 0 25px 3px var(--gold-glow),
            inset 0 2px 8px rgba(0, 0, 0, 0.4),
            0 8px 32px rgba(212, 175, 55, 0.3) !important;
        
        transform: translateY(-2px) scale(1.01);
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div:hover::before {
        opacity: 0.2;
    }

    /* Text color inside selectbox */
    [data-testid="stSidebar"] [data-testid="stSelectbox"] * {
        color: var(--white-pure) !important;
        font-weight: 600 !important;
    }

    /* ============================================
       6. SELECTBOX ICON - Animated Caret
       ============================================ */
    [data-testid="stSidebar"] [data-testid="stSelectbox"] svg {
        fill: var(--gold-primary) !important;
        transition: all 0.3s ease !important;
        filter: drop-shadow(0 2px 4px rgba(212, 175, 55, 0.4));
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div:hover svg {
        fill: var(--gold-light) !important;
        transform: rotate(180deg) scale(1.1);
        filter: drop-shadow(0 4px 8px var(--gold-glow));
    }

    /* ============================================
       7. DROPDOWN MENU - Luxury List
       ============================================ */
    [data-testid="stSidebar"] [data-baseweb="popover"] {
        /* Dark glass morphism */
        background: rgba(15, 39, 68, 0.95) !important;
        backdrop-filter: blur(20px) !important;
        
        border: 2px solid var(--gold-primary) !important;
        border-radius: 12px !important;
        
        box-shadow: 
            0 0 40px 5px var(--gold-glow),
            0 20px 60px rgba(0, 0, 0, 0.8) !important;
        
        overflow: hidden;
    }

    /* Dropdown options */
    [data-testid="stSidebar"] [data-baseweb="popover"] li {
        background: transparent !important;
        color: var(--white-pure) !important;
        
        padding: 1rem 1.5rem !important;
        font-weight: 500 !important;
        font-size: 0.9rem !important;
        
        border-bottom: 1px solid rgba(212, 175, 55, 0.1);
        
        transition: all 0.2s ease !important;
        position: relative;
    }

    /* Gold accent on hover */
    [data-testid="stSidebar"] [data-baseweb="popover"] li::before {
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        bottom: 0;
        width: 0;
        background: linear-gradient(90deg, var(--gold-primary), transparent);
        transition: width 0.3s ease;
    }

    [data-testid="stSidebar"] [data-baseweb="popover"] li:hover {
        background: linear-gradient(
            90deg,
            rgba(212, 175, 55, 0.2) 0%,
            transparent 100%
        ) !important;
        color: var(--gold-light) !important;
        font-weight: 700 !important;
        padding-left: 2rem !important;
        
        border-left: 4px solid var(--gold-primary);
    }

    [data-testid="stSidebar"] [data-baseweb="popover"] li:hover::before {
        width: 100%;
    }

    /* ============================================
       8. CUSTOM SCROLLBAR - Luxury Gold
       ============================================ */
    [data-testid="stSidebar"] [data-baseweb="popover"] ul::-webkit-scrollbar {
        width: 10px;
    }

    [data-testid="stSidebar"] [data-baseweb="popover"] ul::-webkit-scrollbar-track {
        background: var(--navy-dark);
        border-radius: 5px;
    }

    [data-testid="stSidebar"] [data-baseweb="popover"] ul::-webkit-scrollbar-thumb {
        background: linear-gradient(
            180deg,
            var(--gold-primary) 0%,
            var(--gold-light) 50%,
            var(--gold-primary) 100%
        );
        border-radius: 5px;
        border: 2px solid var(--navy-dark);
        
        box-shadow: 0 0 10px var(--gold-glow);
    }

    [data-testid="stSidebar"] [data-baseweb="popover"] ul::-webkit-scrollbar-thumb:hover {
        background: var(--gold-light);
        box-shadow: 0 0 15px var(--gold-glow);
    }

    /* Make radio option labels in main content use black text */
    .main [data-testid="stRadio"] label,
    .main [data-testid="stRadio"] div[role="radiogroup"] > div {
        color: #0F172A !important;
    }
    /* --- 1. STYLE CHO TIÊU ĐỀ CỦA WIDGET (Vd: TẦN SUẤT DỮ LIỆU...) --- */
    [data-testid="stSidebar"] label {
        color: var(--gold-light) !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        
        /* Giữ nguyên UPPERCASE cho tiêu đề như bạn muốn */
        text-transform: uppercase !important; 
        
        font-size: 0.85rem !important;
        letter-spacing: 0.5px;
        margin-bottom: 0.5rem !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }

    /* --- 2. STYLE RIÊNG CHO NÚT RADIO (Hàng năm, Hàng quý) --- */
    /* Khắc phục lỗi xuống dòng: Dùng flex để icon và chữ nằm ngang */
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        display: flex !important;        /* Quan trọng: Xếp ngang */
        align-items: center !important;  /* Căn giữa theo chiều dọc */
        margin-bottom: 8px !important;
        cursor: pointer;
        
        /* Reset lại style chữ cho nội dung lựa chọn (không in hoa, không đậm quá) */
        text-transform: uppercase !important; 
    }

    /* Chỉnh sửa chữ "Hàng năm", "Hàng quý" bên trong */
    [data-testid="stSidebar"] [data-testid="stRadio"] label p {
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        color: white !important;
        margin-bottom: 0 !important;     /* Bỏ margin thừa của thẻ p */
        padding-left: 8px;               /* Khoảng cách giữa nút tròn và chữ */
    }

</style>
""", unsafe_allow_html=True)

def create_plotly_table_from_df(df, title, column_widths=None, highlight_pval_col=None):
    """
    Tạo một bảng Plotly từ Pandas DataFrame, theo style Navy/Gold.
    Bao gồm logic "wow": highlight nền xanh cho p < 0.05 và làm mờ giá trị 'None'.
    """
    if column_widths is None:
        # Tự động tạo độ rộng: Cột 1 rộng, các cột còn lại 80
        column_widths = [100] + [80] * (len(df.columns) - 1)

    header_values = [f"<b>{col}</b>" for col in df.columns]
    cell_values = [df[col].values for col in df.columns]

    # === LOGIC "WOW" NẰM Ở ĐÂY ===
    n_rows = len(df)
    fill_colors = []  # Màu nền
    font_colors = []  # Màu chữ

    for col_idx, col_name in enumerate(df.columns):
        col_fill = []
        col_font = []
        is_pval_col = (col_name == highlight_pval_col)

        for row_idx, val in enumerate(df[col_name]):
            # 1. Màu nền xen kẽ mặc định
            row_color = 'white' if row_idx % 2 == 0 else '#F8F9FA'
            # 2. Màu chữ mặc định
            font_color = '#0A2540'  # Màu chữ Navy đậm

            if is_pval_col:
                try:
                    pval = float(val)
                    if pval < 0.05:
                        # 3. Yếu tố "wow": Nền xanh + Chữ xanh
                        row_color = '#E8F4F8'  # Nền xanh nhạt
                        font_color = '#10A37F'  # Chữ xanh lá (Sig)
                    else:
                        # 4. P-value > 0.05: Chữ đỏ
                        font_color = '#DC2626'  # Chữ đỏ (Not Sig)
                except (ValueError, TypeError):
                    # 5. Fix "None" in đậm: Làm mờ giá trị 'None'/'—'
                    font_color = '#999999'  # Chữ xám mờ
            
            # Xử lý các giá trị không phải p-value (ví dụ: '—')
            elif str(val) == '—' or val is None:
                font_color = '#999999' # Chữ xám mờ

            # Cột đầu tiên (tên biến) luôn căn trái và in đậm
            if col_idx == 0:
                font_color = '#0A2540'  # (Đã đậm sẵn)

            col_fill.append(row_color)
            col_font.append(font_color)

        fill_colors.append(col_fill)
        font_colors.append(col_font)
    # === KẾT THÚC LOGIC "WOW" ===

    fig = go.Figure(data=[go.Table(
        columnwidth=column_widths,
        header=dict(
            values=header_values,
            fill_color='#0A2540',
            font=dict(color='#D4AF37', size=12, family='Inter'),
            align=['left'] + ['right'] * (len(df.columns) - 1),
            height=40,
            line_color='#D4AF37',
            line_width=2
        ),
        cells=dict(
            values=cell_values,
            fill_color=fill_colors,  # <-- Áp dụng màu nền
            font=dict(
                color=font_colors,  # <-- Áp dụng màu chữ
                size=12,
                family='Inter'
            ),
            align=['left'] + ['right'] * (len(df.columns) - 1),
            height=35,
            line_color='#E0E0E0',
            line_width=1
        )
    )])

    # Tính toán chiều cao tự động
    table_height = min(max(150, 40 + (n_rows * 35) + 30), 600)  # Min 150px, Max 600px

    fig.update_layout(
        title=dict(text=f"<b>{title}</b>", font=dict(color="#0A2540", size=16, family="Inter"), x=0.05, y=0.95),
        margin=dict(l=10, r=10, t=70, b=10),
        height=table_height,
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, sans-serif')
    )
    return fig

def create_model_summary_table(model_res, title):
    """
    Tạo bảng Plotly cho kết quả chi tiết của
    Pooled OLS, FEM, REM (từ thư viện linearmodels).
    """
    try:
        # Lấy dữ liệu
        df = pd.DataFrame({
            'Coefficient': model_res.params,
            'Std. Error': model_res.std_errors,
            'T-Stat': model_res.tstats,
            'P-Value': model_res.pvalues
        }).reset_index().rename(columns={'index': 'Biến'})

        # Format
        df['Coefficient'] = df['Coefficient'].apply(lambda x: f"{x:.4f}")
        df['Std. Error'] = df['Std. Error'].apply(lambda x: f"{x:.4f}")
        df['T-Stat'] = df['T-Stat'].apply(lambda x: f"{x:.3f}")
        df['P-Value'] = df['P-Value'].apply(lambda x: f"{x:.4f}")

        return create_plotly_table_from_df(df, title, [120, 80, 80, 80, 80], highlight_pval_col='P-Value')

    except Exception as e:
        st.error(f"Lỗi tạo bảng chi tiết cho {title}: {e}")
        return go.Figure()

def create_fgls_summary_table(fgls_res, title):
    """
    Tạo bảng Plotly cho kết quả chi tiết của FGLS (từ thư viện statsmodels).
    """
    try:
        # Lấy dữ liệu
        df = pd.DataFrame({
            'Coefficient': fgls_res.params,
            'Std. Error': fgls_res.bse,
            'T-Stat': fgls_res.tvalues,
            'P-Value': fgls_res.pvalues
        }).reset_index().rename(columns={'index': 'Biến'})

        # Format
        df['Coefficient'] = df['Coefficient'].apply(lambda x: f"{x:.4f}")
        df['Std. Error'] = df['Std. Error'].apply(lambda x: f"{x:.4f}")
        df['T-Stat'] = df['T-Stat'].apply(lambda x: f"{x:.3f}")
        df['P-Value'] = df['P-Value'].apply(lambda x: f"{x:.4f}")

        return create_plotly_table_from_df(df, title, [120, 80, 80, 80, 80], highlight_pval_col='P-Value')

    except Exception as e:
        st.error(f"Lỗi tạo bảng chi tiết cho {title}: {e}")
        return go.Figure()

# -----------------------------------------------------------------------------
# HÀM TẢI DỮ LIỆU (GIỮ NGUYÊN TỪ FILE MỚI)
# -----------------------------------------------------------------------------
@st.cache_data
def load_master_data(tickers, duration, begin_date, end_date, start_year, end_year):
    # list_df và tickers đã được chuyển ra ngoài
    df_raw = data_loader.load_financial_ratios(tickers, duration)
    cdkt_raw = data_loader.load_balancesheet_data(tickers, duration)
    income_raw = data_loader.load_incomestatement_data(tickers, duration)
    age_df_raw = data_loader.load_company_overviews(tickers)
    gdp_df_raw = data_loader.load_macro_data(start_year, end_year)
    cashflow_raw = data_loader.load_cashflow_data(tickers, duration)
    data_processed = processing.process_financial_ratios(df_raw, duration, begin_date, end_date)
    cdkt_display, cdkt_processed = processing.process_balancesheet(cdkt_raw, duration, begin_date, end_date)
    income_display, income_processed = processing.process_incomestatement(income_raw, duration, begin_date, end_date)
    df_final = processing.create_final_dataframe(
        data_processed, cdkt_processed, income_processed,
        age_df_raw, gdp_df_raw, duration
    )
    cashflow_processed = processing.process_cashflow_for_dashboard(cashflow_raw, duration, begin_date, end_date)
    return df_final, cashflow_processed, cdkt_display, income_display

@st.cache_data
def run_all_models(df_final, duration):
    pooled_res = models_econs.run_pooled_ols(df_final)
    rem_res = models_econs.run_rem(df_final)
    fem_res = models_econs.run_fem(df_final)
    hausman_p = wald_p = wool_p = 0.5
    df_sach = pd.DataFrame()
    res_ols_robust = None

    try:
        hausman_stat, hausman_df, hausman_p = models_econs.hausman_old_logic(fem_res, rem_res)
    except:
        pass

    try:
        wald_W, wald_df, wald_p, res_ols_robust, df_sach = models_econs.run_modified_wald_test(df_final, duration)
    except:
        pass

    try:
        y_var = 'Tobin_Q'
        x_vars = ['roa', 'costToIncome', 'loanOnDeposit', 'SIZE', 'LEV', 'GROWTH', 'AGE', 'GDP', 'IF']
        _, _, df_panel = models_econs._prepare_panel_data(df_final, y_var, x_vars)
        wool_F, wool_p, wool_summary = models_econs.wooldridge_test(df_panel, 'nganhang', 'year', y_var, x_vars)
    except:
        pass

    fgls_res = "Không thể chạy FGLS"
    try:
        fgls_res = models_econs.run_fgls_model(df_final)
    except Exception as e:
        fgls_res = f"Lỗi FGLS: {e}"

    ml_results = models_ml.run_ml_comparison(df_sach, res_ols_robust, duration)
    return fgls_res, hausman_p, wald_p, wool_p, ml_results, pooled_res, fem_res, rem_res

@st.cache_data
def get_bank_tickers():
    """
    Tải danh sách tickers ngân hàng một lần duy nhất, độc lập với bộ lọc ngày.
    """
    list_df = data_loader.load_listing_companies()
    tickers = list_df[list_df['industry'] == "Ngân hàng"].ticker.to_list()
    return sorted(tickers)

# -----------------------------------------------------------------------------
# SIDEBAR
# -----------------------------------------------------------------------------
bank_tickers_list = get_bank_tickers()
st.sidebar.markdown("<h1>🕹️ BẢNG ĐIỀU KHIỂN GIAO DIỆN</h1>", unsafe_allow_html=True)

duration_options_map = {'yearly': 'Hàng năm', 'quarterly': 'Hàng quý'}
duration = st.sidebar.radio(
    "Tần suất dữ liệu:",
    options=list(duration_options_map.keys()),
    index=0,
    format_func=lambda x: duration_options_map[x]
)

st.sidebar.markdown("### 📆 Giai đoạn phân tích")

# --- LỌC NÂNG CẤP ---
if duration == 'yearly':
    bat_dau = st.sidebar.slider("Năm bắt đầu", 2015, 2024, 2015)
    ket_thuc = st.sidebar.slider("Năm kết thúc", 2015, 2024, 2024)
    if ket_thuc < bat_dau:
        st.sidebar.error("⚠️ Năm kết thúc phải ≥ năm bắt đầu")
        st.stop()
    begin_date = bat_dau
    end_date = ket_thuc
    start_year_for_gdp = bat_dau
    end_year_for_gdp = ket_thuc

else: # duration == 'quarterly'
    quarters = ['Q1', 'Q2', 'Q3', 'Q4']
    years = range(2015, 2026)
    all_quarter_options = []
    for year in years:
        for quarter in quarters:
            all_quarter_options.append(f"{quarter}-{year}")
            if year == 2025 and quarter == 'Q3':
                break
        if year == 2025 and quarter == 'Q3':
            break

    max_quarters = len(all_quarter_options)
    num_quarters = st.sidebar.slider(
        "Chọn số quý gần nhất:",
        min_value=4,
        max_value=max_quarters,
        value=12,
        help=f"Phân tích {max_quarters} quý gần nhất, tính lùi từ Q3 2025."
    )
    end_date = all_quarter_options[-1]
    start_index = max(0, len(all_quarter_options) - num_quarters)
    begin_date = all_quarter_options[start_index]
    st.sidebar.caption(f"Đang phân tích: **{begin_date}** đến **{end_date}**")
    start_year_for_gdp = int(begin_date.split('-')[1])
    end_year_for_gdp = int(end_date.split('-')[1])

# --- KẾT THÚC LỌC ---

# TẢI DỮ LIỆU (Sửa lời gọi hàm)
with st.spinner(f"🔄 Đang tải dữ liệu ({duration})..."):
    df_final, cashflow_processed, cdkt_display, income_display = load_master_data(
        bank_tickers_list, # <--- Truyền danh sách ngân hàng vào
        duration, begin_date, end_date, start_year_for_gdp, end_year_for_gdp
    )
    cols_to_coerce = ['Tobin_Q', 'roa', 'costToIncome', 'loanOnDeposit', 'SIZE', 'LEV',
                      'GROWTH', 'AGE', 'GDP', 'IF', 'priceToEarning', 'priceToBook', 'roe']
    for col in cols_to_coerce:
        if col in df_final.columns:
            try:
                df_final[col] = df_final[col].astype(str).str.replace(',', '.', regex=False)
                df_final[col] = pd.to_numeric(df_final[col], errors='coerce')
            except:
                pass

# Chạy tất cả các mô hình kinh tế lượng
with st.spinner('🤖 Đang chạy mô hình (FGLS & ML)...'):
    fgls_res, hausman_p, wald_p, wool_p, ml_results, pooled_res, fem_res, rem_res = run_all_models(df_final, duration)

# Tính toán Financial Health & Investment Analysis
with st.spinner('💰 Đang phân tích đầu tư...'):
    health_metrics = financial_health.calculate_financial_health_metrics(df_final)
    health_scored = financial_health.calculate_health_score(health_metrics)

    risk_return_profile = investment_advisor.calculate_risk_return_profile(df_final, health_scored)
    risk_return_classified = investment_advisor.classify_investment_style(risk_return_profile)

    # Tính toán chi tiết cho Health Report
    detailed_metrics = health_report.calculate_detailed_metrics(df_final)
    growth_metrics = health_report.calculate_growth_metrics(df_final)
    health_trend = health_report.calculate_health_trend(df_final, health_scored)

st.sidebar.markdown("<div class='sidebar-slicer'><h3>🏦 Lọc Chi tiết Ngân hàng</h3></div>", unsafe_allow_html=True)

# 1. Tùy chọn ngân hàng giờ là cố định (từ bank_tickers_list)
bank_options_global = bank_tickers_list
options_global = ["🏛️ Tất cả"] + bank_options_global

# 2. Lấy danh sách ngân hàng CÓ SẴN trong kỳ này
available_banks_in_period = sorted(detailed_metrics['Bank'].unique())

# 3. Kiểm tra xem lựa chọn trước đó (nếu có) có còn hợp lệ không
# Sử dụng session_state để "nhớ"
current_selection = st.session_state.get('global_bank_filter', "🏛️ Tất cả")
current_selection_index = 0

if current_selection in options_global:
    current_selection_index = options_global.index(current_selection)

# 4. Tạo selectbox với index động
global_bank_filter = st.sidebar.selectbox(
    "Chọn một ngân hàng:",
    options=options_global,
    index=current_selection_index,
    key='global_bank_filter'
)

# 5. (Optional) Cảnh báo nếu ngân hàng được chọn không có dữ liệu trong kỳ này
if global_bank_filter != "🏛️ Tất cả" and global_bank_filter not in available_banks_in_period:
    st.sidebar.warning(f"⚠️ {global_bank_filter} không có dữ liệu trong giai đoạn bạn chọn. Dữ liệu chi tiết có thể bị trống.")

# -----------------------------------------------------------------------------
# HERO SECTION (GIỮ NGUYÊN)
# -----------------------------------------------------------------------------
hero_html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        .hero-container {{
            position: relative;
            border-radius: 1.5rem;
            overflow: hidden;
            height: 450px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.4);
        }}
        .hero-bg {{
            position: absolute;
            top: 0; left: 0;
            width: 100%; height: 100%;
            background-size: cover;
            background-position: center;
            transition: opacity 1.5s ease-in-out;
        }}
        .hero-overlay {{
            position: absolute;
            top: 0; left: 0;
            width: 100%; height: 100%;
            background: linear-gradient(to right, rgba(15, 23, 42, 0.95), rgba(15, 23, 42, 0.6), rgba(15, 23, 42, 0.2));
            z-index: 1;
        }}
        .hero-content {{
            position: relative;
            z-index: 2;
            padding: 5rem 4rem;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            max-width: 700px;
        }}
        .hero-title {{
            color: white;
            font-family: 'Inter', sans-serif;
            font-weight: 800;
            font-size: 3.5rem;
            line-height: 1.1;
            margin-bottom: 1.5rem;
            text-shadow: 0 2px 10px rgba(0,0,0,0.3);
        }}
        .highlight-text {{
            background: linear-gradient(120deg, #60A5FA, #3B82F6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .hero-subtitle {{
            color: #E2E8F0;
            font-size: 1.25rem;
            line-height: 1.6;
            margin-bottom: 2.5rem;
            font-weight: 400;
        }}
    </style>
</head>
<body>
    <div class="hero-container">
        <div id="bg1" class="hero-bg" style="opacity: 1; background-image: url('{BANK_BACKGROUND_IMAGES[0]}');"></div>
        <div id="bg2" class="hero-bg" style="opacity: 0; background-image: url('{BANK_BACKGROUND_IMAGES[1]}');"></div>
        <div class="hero-overlay"></div>
        <div class="hero-content">
            <div class="hero-title">
                BANKING ANALYTICS<br>
                <span class="highlight-text">PLATFORM</span>
            </div>
            <div class="hero-subtitle">
                Hệ thống phân tích định giá ngân hàng chuyên sâu sử dụng Machine Learning và Panel Data Econometrics. 
                Cung cấp insights chiến lược cho nhà đầu tư và quản lý cấp cao.
            </div>
            <div class="hero-subtitle">
            </div>
        </div>
    </div>
    <script>
        const images = {json.dumps(BANK_BACKGROUND_IMAGES)};
        let currentIndex = 0;
        const bg1 = document.getElementById('bg1');
        const bg2 = document.getElementById('bg2');
        function nextImage() {{
            currentIndex = (currentIndex + 1) % images.length;
            const activeBg = currentIndex % 2 === 0 ? bg2 : bg1;
            const nextBg = currentIndex % 2 === 0 ? bg1 : bg2;
            nextBg.style.backgroundImage = `url('${{images[currentIndex]}}')`;
            activeBg.style.opacity = '0';
            nextBg.style.opacity = '1';
        }}
        setInterval(nextImage, 4444);
    </script>
</body>
</html>
"""
components.html(hero_html, height=500)

# -----------------------------------------------------------------------------
# BỐ CỤC DASHBOARD - GIỮ NGUYÊN TỪ FILE MỚI
# -----------------------------------------------------------------------------

# 🎯 PHẦN 1: TỔNG QUAN TOÀN NGÀNH
# 🎯 PHẦN 1: TỔNG QUAN TOÀN NGÀNH

# --- 1. CSS DECOR (Làm đẹp giao diện) ---
st.markdown("""
<style>
    /* Biến mỗi st.metric thành một thẻ Card đẹp mắt */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF; /* Nền trắng */
        border: 1px solid #E0E0E0;
        padding: 15px 20px;
        border-radius: 12px; /* Bo góc */
        border-left: 6px solid #C5A059; /* Viền trái màu Vàng Gold điểm nhấn */
        box-shadow: 0 4px 6px rgba(0,0,0,0.04); /* Đổ bóng nhẹ */
        transition: all 0.3s ease; /* Hiệu ứng mượt */
    }

    /* Hiệu ứng khi di chuột vào (Hover) */
    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px); /* Nổi lên */
        box-shadow: 0 8px 15px rgba(0, 51, 102, 0.15); /* Bóng màu xanh Navy nhạt */
        border-left-color: #003366; /* Đổi viền sang xanh Navy khi hover */
    }

    /* Chỉnh màu chữ tiêu đề (Label) */
    div[data-testid="stMetricLabel"] label,
    div[data-testid="stMetricLabel"] div,
    div[data-testid="stMetricLabel"] p {
        color: #64748B !important; /* Màu xám sang trọng */
        font-size: 0.9rem !important;
        font-weight: 600 !important;
    }

    /* Chỉnh màu số liệu (Value) - Màu Xanh Navy Đậm */
    div[data-testid="stMetricValue"] div,
    div[data-testid="stMetricValue"] {
        color: #003366 !important; 
        font-size: 1.8rem !important; /* Số to rõ */
        font-weight: 800 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. TIÊU ĐỀ ---
st.markdown("""
    <div style="text-align: center;">
        <h2 style="
            display: inline-block;
            color: #C5A059; 
            border-bottom: 2px solid #C5A059; 
            padding-bottom: 10px; 
            margin-bottom: 25px; 
            font-size: 1.8rem;
            font-weight: 700;
        ">
        🌟CHỈ SỐ HIỆU SUẤT TOÀN NGÀNH🌟
        </h2>
    </div>
""", unsafe_allow_html=True)

# --- 3. TÍNH TOÁN DỮ LIỆU ---
kpi_data = {
    "Tobin's Q (TB)": visuals.get_kpi_tobinq_val(df_final),
    "ROA (TB)": visuals.get_kpi_roa_val(df_final),
    "ROE (TB)": visuals.get_kpi_roe_val(df_final),
    "P/B (Median)": visuals.get_kpi_pb_val(df_final),
    "P/E (Median)": visuals.get_kpi_pe_val(df_final),
    "CIR (TB)": visuals.get_kpi_cir_val(df_final)
}

# Lọc các KPI hợp lệ
valid_kpis = {k: v for k, v in kpi_data.items() if v and v > 0}

# --- 4. HIỂN THỊ ---
if valid_kpis:
    # Tạo cột (tự động xuống dòng nếu màn hình nhỏ)
    kpi_cols = st.columns(len(valid_kpis))

    # Nội dung giải thích Tobin's Q

    # 1. Cập nhật Tobin's Q (Logic: P/B và Đòn bẩy)
    help_text_tobinq = """
    **Tobin's Q Ratio: Định giá dựa trên Cấu trúc Vốn**

    Trong hệ thống này, Tobin's Q được tính toán trực tiếp từ **P/B** và **Tỷ lệ Vốn chủ sở hữu** để phản ánh chính xác định giá thị trường của tổng tài sản.

    ### 📐 Công thức Tính toán (Công thức Proxy)
    $$ \\text{Tobin's Q} = (\\text{P/B} \\times \\text{ETA}) + (1 - \\text{ETA}) $$

    *Trong đó:*
    * **P/B:** Price to Book Ratio.
    * **ETA:** Equity to Total Assets (Tỷ lệ Vốn chủ sở hữu / Tổng tài sản).
    * *(1 - ETA):* Đại diện cho tỷ lệ Nợ phải trả trên Tổng tài sản.

    ### 🧠 Ý nghĩa Kinh tế
    Công thức này cho thấy giá trị doanh nghiệp được cấu thành từ **Giá trị thị trường của Vốn chủ** cộng với **Nợ phải trả**, chia cho **Tổng tài sản**.

    * **Q > 1:** Thị trường đang trả giá cao hơn cho mỗi đồng tài sản của ngân hàng (kỳ vọng tăng trưởng cao hoặc tài sản vô hình lớn).
    * **Q < 1:** Thị trường định giá thấp hơn giá trị thay thế của tài sản (thường thấy khi nợ xấu cao hoặc lợi nhuận thấp).
    """

    # Icon trang trí cho từng chỉ số (Optional - thêm vào để sinh động)
    icons = {
        "Tobin's Q": "💎",
        "ROA": "📈",
        "ROE": "🚀",
        "P/B": "⚖️",
        "P/E": "💰",
        "CIR": "📉"
    }

    for idx, (label, value) in enumerate(valid_kpis.items()):
        with kpi_cols[idx]:
            # Tìm icon tương ứng (nếu có)
            icon = next((v for k, v in icons.items() if k in label), "📊")
            display_label = f"{icon} {label}"

            if label.startswith("Tobin's Q"):
                st.metric(display_label, f"{value:.3f}", help=help_text_tobinq)

            elif "ROA" in label or "ROE" in label or "CIR" in label:
                st.metric(display_label, f"{value:.2f}%")

            else:
                st.metric(display_label, f"{value:.2f}x")
else:
    st.warning("⚠️ Không có dữ liệu KPI khả dụng")

# Lưu ý: Đã xóa st.markdown('</div>') vì ta không dùng div bao ngoài nữa

# 🎯 PHẦN 2: SỨC KHỎE TÀI CHÍNH TỔNG HỢP (GIỮ NGUYÊN TỪ FILE MỚI)
health_help_text = """
### 🏥 QUY ƯỚC ĐÁNH GIÁ SỨC KHỎE TÀI CHÍNH (CAMELS+)

Hệ thống chấm điểm (Scale 0-100) dựa trên **trọng số hồi quy** từ dữ liệu lịch sử ngành ngân hàng Việt Nam, tập trung vào 5 trụ cột cốt lõi.

---

#### 1. 📊 Bảng Phân loại Tổng thể (Total Score)
| Điểm số (Score) | Xếp hạng | Đánh giá (Rating) | Ý nghĩa Đầu tư |
| :--- | :--- | :--- | :--- |
| **> 80** | 💎 **Xuất sắc** | **Vượt trội** | Ngân hàng đầu ngành (Tier 1), tăng trưởng bền vững, rủi ro thấp. Phù hợp nắm giữ dài hạn. |
| **65 - 80** | 🟢 **Tốt** | **Khả quan** | Hoạt động ổn định, cân bằng tốt giữa lợi nhuận và rủi ro. Tiềm năng tăng giá trung hạn. |
| **50 - 65** | 🟡 **Trung bình** | **Theo dõi** | Có điểm yếu nhất định (VD: Nợ xấu hơi cao hoặc NIM thấp). Cần quan sát thêm các quý tới. |
| **< 50** | 🔴 **Kém** | **Cảnh báo** | Rủi ro cao, chất lượng tài sản suy giảm hoặc đang tái cơ cấu. Chỉ dành cho khẩu vị rủi ro cao. |

---

#### 2. 🧩 Chi tiết 5 Trụ cột Đánh giá

**🛡️ I. An toàn Vốn (Capital Adequacy) - Trọng số 20%**
* *Chỉ số:* **CAR (Capital Adequacy Ratio)**
* *Tiêu chí:* Đánh giá "lớp đệm" vốn để chống chịu các cú sốc tài chính.
* **> 11%:** Rất an toàn (Đạt chuẩn Basel II/III nâng cao).
* **8% - 11%:** Đạt chuẩn quy định NHNN.
* **< 8%:** Cảnh báo rủi ro an toàn vốn.

**⚠️ II. Chất lượng Tài sản (Asset Quality) - Trọng số 25% (QUAN TRỌNG)**
* *Chỉ số:* **NPL (Nợ xấu) & LLR (Bao phủ nợ xấu)**
* *Tiêu chí:* Phản ánh sức khỏe thực sự của bảng cân đối kế toán.
* **NPL < 1%:** Chất lượng tài sản tuyệt vời (Clean Bank).
* **1% - 2%:** Mức tiêu chuẩn chấp nhận được.
* **> 3%:** Mức báo động đỏ (theo tiêu chuẩn NHNN).

**💰 III. Hiệu quả Sinh lời (Profitability) - Trọng số 25%**
* *Chỉ số:* **ROE (Return on Equity) & ROA**
* *Tiêu chí:* Đo lường năng lực tạo ra lợi nhuận cho cổ đông.
* **ROE > 20%:** Hiệu suất sinh lời vượt trội (High Growth).
* **15% - 20%:** Tốt, ổn định.
* **< 10%:** Hiệu quả sử dụng vốn thấp.

**💧 IV. Thanh khoản (Liquidity) - Trọng số 15%**
* *Chỉ số:* **LDR (Loan to Deposit Ratio)**
* *Tiêu chí:* Cân đối giữa việc cho vay và huy động vốn.
* **75% - 85%:** Vùng tối ưu (Tối đa hóa lợi nhuận mà vẫn an toàn).
* **> 90%:** Căng thẳng thanh khoản (Cho vay quá mức huy động).
* **< 70%:** Thừa vốn, chưa tối ưu hóa dòng tiền.

**⚙️ V. Hiệu quả Vận hành (Efficiency) - Trọng số 15%**
* *Chỉ số:* **CIR (Cost to Income Ratio)**
* *Tiêu chí:* Tốn bao nhiêu đồng chi phí để tạo ra 1 đồng doanh thu?
* **CIR < 35%:** Quản trị chi phí xuất sắc (Lợi thế chuyển đổi số).
* **35% - 45%:** Mức trung bình ngành.
* **> 50%:** Bộ máy cồng kềnh, kém hiệu quả.
"""


st.markdown("""
<style>
    /* Container của Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #F8FAFC;
        padding: 8px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
    }

    /* Style cho từng Tab chưa chọn */
    .stTabs [data-baseweb="tab-list"] button {
        font-family: 'Inter', sans-serif;
        font-size: 0.95rem;
        font-weight: 600;
        color: #64748B;
        background-color: transparent;
        border-radius: 8px;
        padding: 10px 20px;
        border: none;
        transition: all 0.3s ease;
    }

    /* Style cho Tab ĐANG CHỌN (Active) */
    .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
        color: #1E3A8A !important;
        background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%) !important;
        border: 1px solid #2563EB !important;
        font-weight: 700;
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.15);
    }

    /* Hiệu ứng hover */
    .stTabs [data-baseweb="tab-list"] button:hover {
        color: #1E3A8A;
        background-color: #F1F5F9;
    }

    /* Ẩn border-bottom mặc định */
    .stTabs [data-baseweb="tab-list"] button[aria-selected="true"]::after {
        display: none;
    }

    /* Content area của tabs */
    .stTabs [data-baseweb="tab-panel"] {
        padding-top: 24px;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. HEADER ĐẸP MẮT (Thay thế st.subheader) ---
st.markdown(f"""
<div style="text-align: center; padding: 10px 0 30px 0;">
    <h1 style="
        font-family: 'Inter', sans-serif;
        font-weight: 900;
        font-size: 2.2rem;
        background: linear-gradient(90deg, #1E3A8A 0%, #2563EB 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 10px 0;
        text-transform: uppercase;
        letter-spacing: 1px;
    ">
         Sức Khỏe Tài Chính Ngân Hàng
    </h1>
    <div style="
        height: 4px;
        width: 80px;
        background: #F59E0B;
        margin: 0 auto 15px auto;
        border-radius: 2px;
    "></div>
    <p style="
        font-size: 1rem;
        color: #64748B;
        max-width: 800px;
        margin: 0 auto;
        line-height: 1.6;
    ">
        Phân tích chuyên sâu và xếp hạng hiệu quả hoạt động dựa trên mô hình CAMELS mở rộng.
    </p>
</div>
""", unsafe_allow_html=True)
st.markdown("""
<style>
    .streamlit-expanderHeader {
        font-weight: 600;
        font-size: 1rem;
        color: #1E3A8A;
        background-color: #F8FAFC;
        border-radius: 8px;
        padding: 12px 16px;
    }
    .streamlit-expanderHeader:hover {
        background-color: #F1F5F9;
    }
</style>
""", unsafe_allow_html=True)

# Thêm CSS để decor expander - theme xanh vàng chuyên nghiệp + font đẹp
st.markdown("""
    <style>
    /* Import font chuyên nghiệp */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Style cho expander header */
    div[data-testid="stExpander"] {
        border: 2px solid transparent;
        border-radius: 12px;
        background: linear-gradient(white, white) padding-box,
                    linear-gradient(135deg, #10b981 0%, #fbbf24 100%) border-box;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.15);
        margin: 15px 0;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Style cho expander button */
    div[data-testid="stExpander"] summary {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white !important;
        font-weight: 600;
        font-size: 16px;
        padding: 15px 20px;
        border-radius: 10px;
        transition: all 0.3s ease;
        letter-spacing: 0.3px;
    }

    div[data-testid="stExpander"] summary:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(16, 185, 129, 0.3);
        background: linear-gradient(135deg, #059669 0%, #047857 100%);
    }

    /* Style cho nội dung bên trong */
    div[data-testid="stExpander"] div[role="region"] {
        padding: 20px;
        background: linear-gradient(to bottom, #f0fdf4, #ffffff);
        border-top: 2px solid #fbbf24;
    }

    /* Style cho text trong expander */
    div[data-testid="stExpander"] div[role="region"] p {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: 15px;
        line-height: 1.7;
        color: #1f2937;
        font-weight: 400;
    }

    div[data-testid="stExpander"] div[role="region"] h1,
    div[data-testid="stExpander"] div[role="region"] h2,
    div[data-testid="stExpander"] div[role="region"] h3,
    div[data-testid="stExpander"] div[role="region"] h4 {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #059669;
        font-weight: 700;
        margin-top: 16px;
        margin-bottom: 8px;
    }

    div[data-testid="stExpander"] div[role="region"] strong {
        color: #047857;
        font-weight: 600;
    }

    div[data-testid="stExpander"] div[role="region"] ul li,
    div[data-testid="stExpander"] div[role="region"] ol li {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        line-height: 1.8;
        margin-bottom: 8px;
        color: #374151;
    }
    </style>
""", unsafe_allow_html=True)

with st.expander("🔥 Hướng dẫn đọc chỉ số Sức khỏe Tài chính"):
    st.markdown(health_help_text, unsafe_allow_html=True)
# --- 3. TẠO TABS ---
health_tab1, health_tab2 = st.tabs(["🏆 Bảng Xếp hạng Tổng thể", "🔥 So sánh Chi tiết (Heatmap)"])
# --- BẮT ĐẦU NỘI DUNG TAB 1 ---
# --- BẮT ĐẦU NỘI DUNG TAB 1 ---
with health_tab1:
    # 1. CSS STYLING (Định nghĩa style ở đây cho gọn code Python)
    st.markdown("""
    <style>
        /* Style cho khung chứa thẻ (Container) */
        .podium-container {
            width: 100%;
            transition: transform 0.3s ease;
        }

        /* Style cho thẻ Card */
        .podium-card {
            background: white;
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid rgba(0,0,0,0.05);
            position: relative;
        }

        /* Header của thẻ */
        .podium-header {
            padding: 15px 10px;
            text-align: center;
            color: white;
        }

        /* Body của thẻ */
        .podium-body {
            padding: 12px;
            text-align: center;
        }

        /* Text hiển thị */
        .podium-icon { font-size: 1.8rem; margin-bottom: 5px; filter: drop-shadow(0 2px 2px rgba(0,0,0,0.2)); }
        .podium-rank { font-size: 0.7rem; font-weight: 800; letter-spacing: 1px; opacity: 0.9; text-transform: uppercase; }
        .podium-bank { font-size: 1.3rem; font-weight: 900; margin-top: 5px; text-shadow: 0 1px 2px rgba(0,0,0,0.2); }
        .podium-score { font-size: 1.6rem; font-weight: 900; color: #003366; line-height: 1; }
        .podium-desc { font-size: 0.65rem; color: #64748B; font-weight: 600; margin-bottom: 8px; text-transform: uppercase; }
    </style>
    """, unsafe_allow_html=True)

    # 2. HEADER TIÊU ĐỀ
    st.markdown("""
    <div style="text-align: center; margin-bottom: 30px; margin-top: 10px;">
        <div style="display: inline-block; padding: 8px 30px; background: linear-gradient(90deg, #003366 0%, #0F172A 100%); border-radius: 30px; border: 1px solid #C5A059; box-shadow: 0 4px 10px rgba(197, 160, 89, 0.2);">
            <span style="color: #C5A059; font-size: 1rem; font-weight: 800; margin-left: 8px; letter-spacing: 1px; text-transform: uppercase;">BẢNG VÀNG THÀNH TÍCH</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 3. XỬ LÝ DỮ LIỆU
    # Kiểm tra an toàn dữ liệu
    if isinstance(health_scored, pd.DataFrame) and 'Health_Score' in health_scored.columns:
        # Lấy Top 3
        top3 = health_scored.sort_values('Health_Score', ascending=False).head(3).reset_index(drop=True)

        # Cấu hình hiển thị (Màu, Shadow, Scale)
        # Cấu hình hiển thị (Luxury Metals - Sang trọng)
        configs = {
            0: {  # TOP 1: Vàng Sâm-panh (Champagne Gold)
                "grad": "linear-gradient(135deg, #F9F2D5 0%, #D4AF37 100%)",
                "icon": "👑",
                "title": "TOP 1",
                "shadow": "0 15px 35px rgba(212, 175, 55, 0.4)",
                "scale": "1.1",
                "margin_top": "0px",
                "text_color": "#856404"  # Chữ màu nâu vàng đậm
            },
            1: {  # TOP 2: Bạch Kim (Platinum)
                "grad": "linear-gradient(135deg, #F5F7FA 0%, #9BA5B6 100%)",
                "icon": "🥈",
                "title": "TOP 2",
                "shadow": "0 10px 20px rgba(155, 165, 182, 0.3)",
                "scale": "0.95",
                "margin_top": "35px",
                "text_color": "#334155"  # Chữ màu xám xanh
            },
            2: {  # TOP 3: Vàng Hồng (Rose Gold)
                "grad": "linear-gradient(135deg, #FCECE9 0%, #D69E8E 100%)",
                "icon": "🥉",
                "title": "TOP 3",
                "shadow": "0 10px 20px rgba(214, 158, 142, 0.3)",
                "scale": "0.95",
                "margin_top": "35px",
                "text_color": "#884638"  # Chữ màu nâu đỏ
            }
        }

        # Tạo cột: Trái (Bạc) - Giữa (Vàng) - Phải (Đồng)
        col_silver, col_gold, col_bronze = st.columns([1, 1.1, 1], gap="small")


        # Hàm render thẻ (Đơn giản hóa HTML để tránh lỗi)
        def render_card(idx, col):
            if idx < len(top3):
                row = top3.iloc[idx]
                conf = configs[idx]

                with col:
                    # Sử dụng f-string đơn giản
                    st.markdown(f"""
                    <div class="podium-container" style="margin-top: {conf['margin_top']};">
                        <div class="podium-card" style="box-shadow: {conf['shadow']}; transform: scale({conf['scale']});">
                            <div class="podium-header" style="background: {conf['grad']};">
                                <div class="podium-icon">{conf['icon']}</div>
                                <div class="podium-rank">{conf['title']}</div>
                                <div class="podium-bank">{row['Bank']}</div>
                            </div>
                            <div class="podium-body">
                                <div class="podium-score">{row['Health_Score']:.1f}</div>
                                <div class="podium-desc">Điểm tổng hợp</div>
                                <div style="width: 100%; height: 5px; background: #F1F5F9; border-radius: 3px;">
                                    <div style="width: {row['Health_Score']}%; height: 100%; background: {conf['grad']}; border-radius: 3px;"></div>
                                </div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)


        # Gọi hàm theo thứ tự PODIUM
        render_card(1, col_silver)  # Hạng 2
        render_card(0, col_gold)  # Hạng 1
        render_card(2, col_bronze)  # Hạng 3

    else:
        st.warning("⚠️ Dữ liệu chưa sẵn sàng.")

    # =========================================================================
    # PHẦN 2: BIỂU ĐỒ XẾP HẠNG CHI TIẾT (XUỐNG DƯỚI)
    # =========================================================================

    st.markdown("---")  # Đường kẻ phân cách


    # Gọi biểu đồ
    st.plotly_chart(financial_health.create_ranking_chart(health_scored), use_container_width=True)

with health_tab2:
    st.markdown('<div class="executive-card">', unsafe_allow_html=True)
    st.markdown("### 🔥 Heatmap So sánh Chỉ số")
    st.plotly_chart(financial_health.create_heatmap_comparison(health_scored), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# 🎯 PHẦN 3: BÁO CÁO SỨC KHỎE CHI TIẾT (THEO NGÂN HÀNG)
# --- PHẦN 3: BÁO CÁO SỨC KHỎE CHI TIẾT ---
st.markdown(f"""
<div style="text-align: center; padding: 10px 0 30px 0;">
    <h1 style="
        font-family: 'Inter', sans-serif;
        font-weight: 900;
        font-size: 1.6rem;
        background: linear-gradient(90deg, #1E3A8A 0%, #2563EB 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 10px 0;
        text-transform: uppercase;
        letter-spacing: 1px;
        line-height: 1.3;
        max-width: 900px;
        margin-left: auto;
        margin-right: auto;
    ">
        BÁO CÁO SỨC KHỎE TÀI CHÍNH CHI TIẾT
    </h1>
    <div style="
        height: 4px;
        width: 80px;
        background: #F59E0B;
        margin: 0 auto 15px auto;
        border-radius: 2px;
    "></div>
    <p style="
        font-size: 0.9rem;
        color: #64748B;
        max-width: 800px;
        margin: 0 auto;
        line-height: 1.6;
    ">
        Xem biểu đồ Radar và phân tích sâu từng chỉ số của ngân hàng bạn quan tâm.
    </p>
</div>
""", unsafe_allow_html=True)

# SỬA LỖI 1: Sửa lại điều kiện 'if' cho đúng với giá trị trong selectbox
if global_bank_filter == "🏛️ Tất cả":
    st.info("💡 Vui lòng chọn một ngân hàng cụ thể từ bộ lọc bên Sidebar để xem báo cáo chi tiết.")
else:
    # === BẮT ĐẦU SỬA LỖI 2: Dùng components.html ===
    
    selected_bank_ticker = global_bank_filter
    
    # 1. Lấy Tên đầy đủ từ Dictionary
    bank_full_name = BANK_FULL_NAMES.get(selected_bank_ticker, selected_bank_ticker)
    
    # 2. Lấy Năm thành lập (từ df_final đã tải)
    try:
        bank_info_row = df_final[df_final['nganhang'] == selected_bank_ticker].iloc[0]
        established_year = int(bank_info_row['establishedYear'])
    except Exception:
        established_year = "N/A"

    # 3. Gọi AI để lấy tổng quan (Hàm này đã được @st.cache_data)
    try:
        bank_overview = get_bank_overview(bank_full_name)
        if "LỖI:" in bank_overview or "không có thông tin" in bank_overview.lower():
            bank_overview = f"Tổng quan về {bank_full_name} đang được cập nhật."
    except Exception:
        bank_overview = "" # Để trống nếu API lỗi hoàn toàn

    # 4. Tạo chuỗi HTML
    # (Thêm thẻ <style> nội bộ để đảm bảo font chữ được áp dụng)
    bank_info_html = f"""
    <style>
        .card-container {{
            font-family: 'Inter', sans-serif;
        }}
        .card-h2 {{
            margin: 0 0 10px 0; 
            border: none; 
            padding: 0; 
            font-size: 1.75rem; 
            line-height: 1.3;
            font-family: 'Playfair Display', serif;
            font-weight: 700;
            color: #0A2540; /* var(--primary-navy) */
        }}
        .card-p {{
            font-size: 0.95rem; 
            color: #334155; 
            margin: 0; 
            line-height: 1.6;
        }}
    </style>
    
    <div class="executive-card card-container" style="border-top: 5px solid #0A2540; margin-top: -1rem;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
            
            <div style="padding-right: 2rem;">
                <h2 class="card-h2">
                    {bank_full_name} ({selected_bank_ticker})
                </h2>
                <p class="card-p">
                    {bank_overview}
                </p>
            </div>
            
            <div style="text-align: right; min-width: 150px; border-left: 2px solid #F1F5F9; padding-left: 1.5rem;">
                <p style="font-size: 0.8rem; color: #64748B; margin: 0 0 5px 0; font-weight: 600; text-transform: uppercase;">Năm thành lập</p>
                <p style="font-size: 2.5rem; color: #0A2540; font-weight: 800; margin: 0; line-height: 1; font-family: 'Playfair Display', serif;">
                    {established_year}
                </p>
            </div>
        </div>
    </div>
    """
    
    # 5. Hiển thị Card bằng components.html
    # Thêm height để đảm bảo không bị cắt
    components.html(bank_info_html, height=121) 

    # === KẾT THÚC SỬA ===

    selected_bank_report = global_bank_filter
    
    report_tab1, report_tab2, report_tab3 = st.tabs([
        "〽️ Tổng quan (Xu hướng)",
        "📋 Cân đối Kế toán",
        "💪🏻 Phân tích Radar (Sức khỏe)"
    ])

    with report_tab1:
        st.markdown('<div class="executive-card">', unsafe_allow_html=True)

        st.markdown(f"### 👉 Chỉ số Chính - {selected_bank_report}")
        kpis = health_report.create_overview_kpi_cards(detailed_metrics, selected_bank_report)

        kpi_cols = st.columns(4)
        kpi_items = list(kpis.items())
        for idx, col in enumerate(kpi_cols):
            with col:
                for i in range(idx, len(kpi_items), 4):
                    label, value = kpi_items[i]

                    # Định nghĩa màu Vàng Kim Gold
                    GOLD_COLOR = '#FFC72C'

                    st.markdown(f"""
                    <div style='background: #F8F9FA; padding: 1rem; border-radius: 8px; 
                                margin-bottom: 0.75rem; border-left: 4px solid {GOLD_COLOR};'>
                        <p style='color: #64748B; font-size: 0.8rem; margin: 0; font-weight: 600;'>{label}</p>
                        <p style='color: #0F172A; font-size: 1.3rem; font-weight: 800; margin: 0.25rem 0 0 0;'>{value}</p>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("---")

        # --- 1. Hiệu quả Sinh lời (ROE & ROA) - Dòng RIÊNG BIỆT (Full Width) ---
        st.markdown("### 1.Hiệu quả Sinh lời (ROE & ROA)")
        st.plotly_chart(health_report.create_profitability_chart(df_final, selected_bank_report, duration),
                        use_container_width=True)

        st.markdown("---")  # Đường phân cách

        # --- 2. Tỷ lệ Cho vay / Huy động (LDR) - Dòng RIÊNG BIỆT (Full Width) ---
        st.markdown("### 2.Tỷ lệ Cho vay / Huy động (LDR %)")
        st.plotly_chart(health_report.create_ldr_chart(df_final, selected_bank_report, duration),
                        use_container_width=True)

        st.markdown("---")

        # --- 3. Xu hướng Tăng trưởng & Chất lượng Tài sản - Cùng hàng ngang ---

        # Tạo 2 cột song song (chia 50% - 50%)
        col_chart_growth, col_chart_asset = st.columns(2)

        with col_chart_growth:
            # 3a. Xu hướng Tăng trưởng Bền vững (Tín dụng & EPS)
            st.markdown("#### 3a.XU HƯỚNG TĂNG TRƯỞNG BỀN VỮNG")
            st.plotly_chart(health_report.create_growth_chart(df_final, selected_bank_report, duration),
                            use_container_width=True)

        with col_chart_asset:
            # 3b. Xu hướng Chất lượng Tài sản (NPL & Coverage)
            st.markdown("#### 3b.XU HƯỚNG CHẤT LƯỢNG TÀI SẢN")
            st.plotly_chart(health_report.create_asset_quality_chart(df_final, selected_bank_report, duration),
                            use_container_width=True)

        st.markdown("---")

        # --- 4. Lịch sử Sức khỏe Tài chính Tổng thể - Dòng RIÊNG BIỆT (Full Width) ---
        st.markdown("### 4.LỊCH SỬ SỨC KHỎE TÀI CHÍNH")
        st.plotly_chart(health_report.create_health_trend_chart(health_trend, selected_bank_report),
                        use_container_width=True)

        st.markdown('</div>', unsafe_allow_html=True)

    with report_tab2:
        st.markdown('<div class="executive-card">', unsafe_allow_html=True)

        # --- 1. Biểu đồ Cân đối Kế toán (Dòng riêng biệt, Full Width) ---
        st.markdown("### Cơ cấu Cân đối Kế toán - Top 10 Ngân hàng")
        st.plotly_chart(health_report.create_balance_sheet_chart(detailed_metrics), use_container_width=True)

        st.markdown("---")  # Đường ngăn cách giữa hai biểu đồ

        # --- 2. Biểu đồ Cơ cấu Vốn (Dòng riêng biệt, Full Width) ---
        st.plotly_chart(
            # ĐÃ SỬA LỖI: Truyền trực tiếp biến selected_bank_report (giả định là chuỗi tên ngân hàng)
            health_report.create_capital_structure_pie(detailed_metrics, selected_bank_report),
            use_container_width=True
        )

        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with report_tab3:
        st.markdown('<div class="executive-card">', unsafe_allow_html=True)

        # 1. Tên tiêu đề lớn cho báo cáo sức khỏe
        st.markdown(
            f"<h2 style='text-align: center; color: #1E40AF; margin-bottom: 2rem;'>ĐÁNH GIÁ SỨC KHỎE TÀI CHÍNH (BANK HEALTH CHECK)</h2>",
            unsafe_allow_html=True)

        try:
            # Giả định: bank_health_info đã là một Series/Dictionary chứa dữ liệu
            bank_health_info = health_scored[health_scored['Bank'] == selected_bank_report].iloc[0]

            # Thiết lập cột (Tỷ lệ 3:2 cho Biểu đồ Radar)
            col_radar_chart, col_radar_info = st.columns([3, 2], gap="large")  # Tăng tỷ lệ cho biểu đồ lớn hơn

            # --- Cột 1: BIỂU ĐỒ RADAR ---
            with col_radar_chart:

                # Giả định hàm create_radar_chart đã dùng màu sắc WOW
                st.plotly_chart(financial_health.create_radar_chart(health_scored, selected_bank_report),
                                use_container_width=True)

            # --- Cột 2: INFO CARD HIỆN ĐẠI (WOW Factor) ---
            with col_radar_info:
                # Xác định màu sắc động cho Classification
                classification = bank_health_info['Classification']
                if classification == 'Tốt':
                    class_color = '#059669'  # Xanh lá
                    class_bg = '#ECFDF5'
                elif classification == 'Trung bình':
                    class_color = '#D97706'  # Vàng Cam
                    class_bg = '#FFFBEB'
                else:
                    class_color = '#DC2626'  # Đỏ
                    class_bg = '#FEF2F2'

                radar_info_html = f"""
                <div style="
                    margin-top: 1rem; 
                    padding: 1.8rem; 
                    background: linear-gradient(135deg, #F8FAFC 0%, #FFFFFF 100%); 
                    border-radius: 16px; 
                    border: 1px solid #E5E7EB; 
                    box-shadow: 0 10px 25px rgba(0,0,0,0.1);
                ">
                    <h3 style="
                        color: #1E40AF; 
                        margin-top: 0; 
                        padding-bottom: 0.75rem; 
                        font-size: 1.6rem;
                        font-weight: 800;
                        border-bottom: 3px solid #E5E7EB;
                    ">
                        CHỈ SỐ TỔNG HỢP
                    </h3>

                  
                   <div style="margin: 2rem 0 2rem 0; text-align: center;">
                        <p style="
                            font-size: 1rem; 
                            color: #6B7280; 
                            text-transform: uppercase; 
                            font-weight: 700; 
                            margin-bottom: 0.5rem;
                        ">
                            HEALTH SCORE | {selected_bank_report}
                        </p>
                        <p style="
                            font-size: 4rem; 
                            font-weight: 900; 
                            color: #10B981; /* Xanh lá nổi bật */
                            margin: 0; 
                            text-shadow: 2px 2px 4px rgba(0, 185, 129, 0.4);
                        ">
                            {bank_health_info['Health_Score']:.1f}
                            <span style="font-size: 1.5rem; color: #9CA3AF;">/100</span>
                        </p>
                    </div>

                  
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">

                    
                        <div style="
                            background: #FFFFFF; 
                            padding: 1.25rem; 
                            border-radius: 10px; 
                            box-shadow: 0 4px 8px rgba(0,0,0,0.08);
                            border-left: 5px solid #3B82F6; /* Viền màu xanh dương */
                        ">
                            <p style="font-size: 0.9rem; font-weight: 600; color: #64748B; margin: 0;">XẾP HẠNG</p>
                            <p style="font-size: 1.8rem; font-weight: 900; color: #1E40AF; margin: 0.25rem 0 0 0;">
                                #{int(bank_health_info['Rank'])}
                            </p>
                        </div>

                      
                        <div style="
                            background: {class_bg}; 
                            padding: 1.25rem; 
                            border-radius: 10px; 
                            box-shadow: 0 4px 8px rgba(0,0,0,0.08);
                            border-left: 5px solid {class_color};
                        ">
                            <p style="font-size: 0.9rem; font-weight: 600; color: #64748B; margin: 0;">PHÂN LOẠI</p>
                            <p style="font-size: 1.3rem; font-weight: 800; color: {class_color}; margin: 0.25rem 0 0 0;">
                                {bank_health_info['Classification']}
                            </p>
                        </div>
                    </div>
                </div>
                """
                components.html(radar_info_html, height=450)

        except IndexError:
            st.warning(
                f"⚠️ Không tìm thấy dữ liệu sức khỏe tài chính cho **{selected_bank_report}**. Vui lòng chọn một ngân hàng hợp lệ.")

        st.markdown('</div>', unsafe_allow_html=True)
# 🎯 PHẦN 6: KHÁM PHÁ DỮ LIỆU (DATA EXPLORATION)
st.markdown("""
    <div style="text-align: center;">
        <h2 style="
            display: inline-block;
            color: #C5A059; 
            border-bottom: 2px solid #C5A059; 
            padding-bottom: 10px; 
            margin-bottom: 25px; 
            font-size: 1.8rem;
            font-weight: 700;
        ">
       📜KHÁM PHÁ DỮ LIỆU CHI TIẾT📜
        </h2>
    </div>
""", unsafe_allow_html=True)
# Lọc dữ liệu dựa trên global_bank_filter
if global_bank_filter == "🏛️ Tất cả":
    df_final_filtered = df_final
    cdkt_filtered = cdkt_display
    income_filtered = income_display
    cashflow_filtered = cashflow_processed
else:
    df_final_filtered = df_final[df_final['nganhang'] == global_bank_filter].copy()
    try:
        cdkt_filtered = cdkt_display[cdkt_display['nganhang'] == global_bank_filter].copy()
    except Exception:
        cdkt_filtered = pd.DataFrame()
    try:
        income_filtered = income_display[income_display['nganhang'] == global_bank_filter].copy()
    except Exception:
        income_filtered = pd.DataFrame()
    try:
        cashflow_filtered = cashflow_processed[cashflow_processed['nganhang'] == global_bank_filter].copy()
    except Exception:
        cashflow_filtered = pd.DataFrame()

tab_vis, tab_cdkt, tab_kqkd, tab_lctt = st.tabs([
    "📉 Biểu đồ Trực quan",
    "📑 Bảng CĐKT",
    "🗐 Báo cáo KQKD",
    "💲Báo cáo Lưu chuyển Tiền tệ"
])

with tab_vis:
    # 1. Cấu hình giới hạn trục X (Logic thông minh)
    if duration == 'yearly':
        # Nếu là Năm: Lấy giá trị từ Slicer (bat_dau, ket_thuc)
        limit_start = bat_dau
        limit_end = ket_thuc
    else:
        # Nếu là Quý: Để None (để Plotly tự vẽ theo Category)
        limit_start = None
        limit_end = None

    # 2. Vẽ các biểu đồ (Đã truyền tham số limit)
    st.plotly_chart(
        visuals.plot_avg_tobinq_over_time(df_final_filtered, duration, start_limit=limit_start, end_limit=limit_end), 
        width='stretch'
    )
    
    st.plotly_chart(
        visuals.plot_avg_roa_roe_over_time(df_final_filtered, duration, start_limit=limit_start, end_limit=limit_end), 
        width='stretch'
    )
    
    st.plotly_chart(
        visuals.plot_avg_pe_pb_over_time(df_final_filtered, duration, start_limit=limit_start, end_limit=limit_end), 
        width='stretch'
    )
    
    st.plotly_chart(
        visuals.plot_avg_bank_vars_over_time(df_final_filtered, duration, start_limit=limit_start, end_limit=limit_end), 
        width='stretch'
    )
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(visuals.plot_scatter_roa_tobinq(df_final_filtered), width='stretch')
        st.plotly_chart(visuals.plot_boxplot_tobinq_by_bank(df_final_filtered), width='stretch')
    with c2:
        st.plotly_chart(visuals.plot_scatter_size_tobinq(df_final_filtered), width='stretch')
        st.plotly_chart(visuals.plot_boxplot_roa_by_bank(df_final_filtered), width='stretch')

# (NÂNG CẤP LAYOUT BẢNG)
with tab_cdkt:
    st.markdown(f"### 📑 Bảng CĐKT - {global_bank_filter}")
    # Bọc trong container để tạo thanh cuộn 500px và style
    st.markdown('<div class="raw-data-table-container">', unsafe_allow_html=True)
    st.markdown(
        cdkt_filtered.to_html(index=False, classes='raw-data-table', border=0, na_rep='—'),
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

# (NÂNG CẤP LAYOUT BẢNG)
with tab_kqkd:
    st.markdown(f"### 🗐 Báo cáo KQKD - {global_bank_filter}")
    st.markdown('<div class="raw-data-table-container">', unsafe_allow_html=True)
    st.markdown(
        income_filtered.to_html(index=False, classes='raw-data-table', border=0, na_rep='—'),
unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

# (NÂNG CẤP LAYOUT BẢNG)
with tab_lctt:
    st.markdown(f"### 💲Báo cáo Lưu chuyển Tiền tệ - {global_bank_filter}")
    st.markdown('<div class="raw-data-table-container">', unsafe_allow_html=True)
    st.markdown(
        cashflow_filtered.to_html(index=False, classes='raw-data-table', border=0, na_rep='—'),
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)
# 🎯 PHẦN 4: KHUYẾN NGHỊ ĐẦU TƯ (GIỮ NGUYÊN TỪ FILE MỚI)
st.markdown("""
    <div style="text-align: center;">
        <h2 style="
            display: inline-block;
            color: #C5A059; 
            border-bottom: 2px solid #C5A059; 
            padding-bottom: 10px; 
            margin-bottom: 25px; 
            font-size: 1.8rem;
            font-weight: 700;
        ">
       🧠 KHUYẾN NGHỊ ĐẦU TƯ THÔNG MINH 🧠 
        </h2>
    </div>
""", unsafe_allow_html=True)

invest_tab1, invest_tab2, invest_tab3 = st.tabs([
    "🎯 Risk-Return Matrix",
    "💼 Portfolio Suggestions", 
    "🏦 Chi tiết từng Ngân hàng"
])

with invest_tab1:
    st.markdown('<div class="executive-card">', unsafe_allow_html=True)
    st.plotly_chart(investment_advisor.create_risk_return_scatter(risk_return_classified), use_container_width=True)

    st.markdown("""
        <div style="text-align: center;">
            <h2 style="
                display: inline-block;
                color: #C5A059; 
                border-bottom: 2px solid #C5A059; 
                padding-bottom: 10px; 
                margin-bottom: 25px; 
                font-size: 1.8rem;
                font-weight: 700;
            ">
           🖊️TỔNG HỢP KHUYẾN NGHỊ ĐẦU TƯ🖊️ 
            </h2>
        </div>
    """, unsafe_allow_html=True)
    summary_df = risk_return_classified[
        ['Bank', 'Investment_Advice', 'Expected_Return', 'Risk_Score', 'Health_Score']].copy()
    summary_df.columns = ['Ngân hàng', 'Khuyến nghị', 'ROE dự kiến (%)', 'Điểm Rủi ro', 'Sức khỏe (0-100)']
    summary_df = summary_df.sort_values('Sức khỏe (0-100)', ascending=False)

    # --- THAY THẾ ST.DATAFRAME BẰNG BẢNG ĐẸP ---
    # Gọi hàm từ modules.visuals (nhớ import visuals ở đầu file app.py)
    st.plotly_chart(visuals.create_investment_table(summary_df), use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)
with invest_tab2:
    st.markdown("### 💼 Gợi ý Danh mục Đầu tư theo Khẩu vị Rủi ro")

    risk_appetite = st.selectbox(
        "Chọn chiến lược đầu tư của bạn:",
        options=['CONSERVATIVE', 'BALANCED', 'AGGRESSIVE'],
        # Format_func hiển thị tên đẹp hơn trong hộp
        format_func=lambda x: {
            'CONSERVATIVE': '🛡️ Ưu tiên an toàn',
            'BALANCED': '⚖️Risk-Return hài hòa',
            'AGGRESSIVE': '🔥Tối đa hóa lợi nhuận'
        }[x]
    )


    portfolio = investment_advisor.suggest_portfolio(risk_return_classified, risk_appetite)

    st.markdown(f"""
    <div style='
        background: linear-gradient(135deg, #f0f4ff 0%, #e0e7ff 100%); /* Light lavender/blue gradient */
        padding: 20px 25px; 
        border-radius: 16px; 
        border: 1px solid #c3dafe; /* Subtle border */
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05); /* Soft shadow */
        margin: 1.5rem 0;
        transition: all 0.3s ease;
    '>
        <div style='display: flex; align-items: center; margin-bottom: 10px;'>
            <span style='
                font-size: 24px; 
                color: #4f46e5; /* Indigo color for icon */
                margin-right: 12px;
                line-height: 1;
            '>
                💥💥💥
            </span>
            <h3 style='
                color: #1e3a8a; /* Darker blue for heading */
                margin: 0; 
                font-weight: 600;
                font-size: 1.3rem;
            '>
                Chiến lược Đầu tư: {portfolio['strategy']}
            </h3>
        </div>
        <hr style='border: none; border-top: 1px solid #d1d5db; margin: 10px 0 15px 0;'>
        <p style='
            color: #374151; /* Dark gray for rationale */
            margin: 0; 
            font-size: 1.0rem;
            line-height: 1.6;
        '>
            {portfolio['rationale']}
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <style>
        /* CSS cho tiêu đề chính */
        .exclusive-header-container {
            display: flex;
            align-items: center;
            padding: 5px 0 10px 0; /* Giảm padding trên dưới */
            margin: 30px 0 15px 0;
            border-bottom: 1px solid #D1D5DB; /* Đường viền xám rất mảnh */
            position: relative;
        }

        /* Thanh ngang Vàng Kim (Gold Accent Line) */
        .exclusive-header-container::after {
            content: '';
            position: absolute;
            bottom: -1px; /* Dịch lên 1px để thanh Vàng kim đè lên viền xám */
            left: 0;
            height: 3px; /* Thanh mỏng và tinh tế */
            width: 30%; /* Chiều dài ngắn, thể hiện sự cao cấp */
            background-color: #FBBF24; /* Màu Vàng Kim */
            border-radius: 1px;
        }

        /* Icon và Text đều dùng màu xám đậm */
        .exclusive-icon, .exclusive-header-text {
            color: #374151; /* Màu Xám Đen (Charcoal Gray) */
        }

        .exclusive-icon {
            font-size: 1.8rem; 
            margin-right: 12px;
            line-height: 1;

        }

        .exclusive-header-text {
            font-weight: 600; /* Medium Bold */
            font-size: 1.5rem;
            margin: 0;
            letter-spacing: 0.5px; /* Tăng khoảng cách chữ nhẹ */
        }

        /* Chú thích phụ (Subtle Note) */
        .exclusive-note {
            color: #9CA3AF; /* Màu xám nhạt */
            font-size: 0.85rem;
            margin-left: 15px;
            align-self: flex-end;
            padding-bottom: 2px;
            font-style: italic;
        }
    </style>

    <div class="exclusive-header-container">
        <i class="fas fa-building exclusive-icon"></i>
        <h4 class="exclusive-header-text">📝DANH SÁCH NGÂN HÀNG ĐƯỢC ĐỀ XUẤT</h4>
        <span class="exclusive-note">Phân tích dựa trên tiêu chí uy tín</span>
    </div>
    """, unsafe_allow_html=True)

    # Ghi chú: Streamlit đã tự động tải Font Awesome Icons,
    # nên bạn chỉ cần sử dụng class 'fas fa-university'.

    for bank_info in portfolio['banks']:
        advice_color = '#10B981' if 'BUY' in bank_info['advice'] and 'STRONG' in bank_info['advice'] else \
                      '#3B82F6' if 'BUY' in bank_info['advice'] else \
                      '#F59E0B' if 'AGGRESSIVE' in bank_info['advice'] or 'SPECULATIVE' in bank_info['advice'] else \
                      '#6B7280'

        st.markdown(f"""
        <div style='background: #FFFFFF; border: 2px solid {advice_color}; border-radius: 12px; 
                    padding: 1.25rem; margin-bottom: 1rem; box-shadow: 0 2px 8px rgba(0,0,0,0.1);'>
            <div style='display: flex; justify-content: space-between; align-items: center;'>
                <div>
                    <h4 style='color: #0F172A; margin: 0 0 0.5rem 0;'>{bank_info['name']}</h4>
                    <p style='color: {advice_color}; font-weight: 700; margin: 0; font-size: 0.9rem;'>
                        {bank_info['advice']}
                    </p>
                </div>
                <div style='text-align: right;'>
                    <p style='color: #64748B; font-size: 0.8rem; margin: 0;'>ROE dự kiến</p>
                    <p style='color: #0F172A; font-size: 1.5rem; font-weight: 800; margin: 0;'>
                        {bank_info['expected_return']:.2f}%
                    </p>
                </div>
            </div>
            <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 1rem; 
                        padding-top: 1rem; border-top: 1px solid #E5E7EB;'>
                <div>
                    <p style='color: #64748B; font-size: 0.8rem; margin: 0;'>Rủi ro</p>
                    <p style='color: #0F172A; font-weight: 600; margin: 0;'>{bank_info['risk']:.2f}</p>
                </div>
                <div>
                    <p style='color: #64748B; font-size: 0.8rem; margin: 0;'>Sức khỏe</p>
                    <p style='color: #10B981; font-weight: 600; margin: 0;'>{bank_info['health']:.1f}/100</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

with invest_tab3:
    st.markdown('<div class="executive-card">', unsafe_allow_html=True)

    if global_bank_filter == "🏛️ Tất cả":
        st.info("💡 Vui lòng chọn một ngân hàng cụ thể từ bộ lọc bên Sidebar để xem khuyến nghị chi tiết.")
    else:
        selected_bank_invest = global_bank_filter

        recommendation = investment_advisor.generate_investment_recommendation(
            selected_bank_invest,
            risk_return_classified,
            health_scored
        )

        st.markdown(f"""
        <div style='background: linear-gradient(135deg, {recommendation['color']}15 0%, {recommendation['color']}05 100%); 
                    border: 3px solid {recommendation['color']}; border-radius: 15px; padding: 2rem; margin-bottom: 2rem;'>
            <div style='display: flex; justify-content: space-between; align-items: center;'>
                <div>
                    <h2 style='color: #0F172A; margin: 0 0 0.5rem 0;'>{selected_bank_invest}</h2>
                    <h3 style='color: {recommendation['color']}; margin: 0;'>{recommendation['action']}</h3>
                </div>
                <div style='text-align: right;'>
                    <p style='color: #64748B; font-size: 0.9rem; margin: 0;'>Độ tin cậy</p>
                    <p style='color: {recommendation['color']}; font-size: 1.8rem; font-weight: 900; margin: 0;'>
                        {recommendation['confidence']}
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_reasons, col_metrics = st.columns([3, 2], gap="large")

        with col_reasons:
            # 1. Tiêu đề (Đã định dạng lại)
            st.markdown("""
            <div style='display: flex; align-items: center; margin-bottom: 15px; padding-bottom: 5px; border-bottom: 2px solid #D1D5DB;'>
                <span style='font-size: 1.5rem; color: #6B7280; margin-right: 10px;'>💡</span>
                <h4 style='color: #1F2937; margin: 0; font-weight: 700; font-size: 1.25rem;'>LÝ DO KHUYẾN NGHỊ</h4>
            </div>
            """, unsafe_allow_html=True)

            # 2. Vòng lặp hiển thị từng lý do (Sử dụng thẻ Quote Block)
            for reason in recommendation['reasons']:
                st.markdown(f"""
                <div style='
                    background: #F8F9FA; /* Nền xám nhạt */
                    padding: 1rem 1rem 1rem 1.5rem; /* Tăng padding trái để tạo không gian */
                    border-radius: 10px; 
                    margin-bottom: 10px; 
                    border-left: 4px solid {recommendation['color']}; /* Thanh màu nhấn mạnh */
                    box-shadow: 0 1px 4px rgba(0,0,0,0.05); /* Shadow rất nhẹ */
                    position: relative;
                '>
                    <span style='
                        position: absolute; 
                        top: 50%; 
                        left: 5px; 
                        transform: translateY(-50%); 
                        font-size: 0.8rem; 
                        color: {recommendation['color']}; 
                        opacity: 0.7;
                    '>
                        ▸
                    </span>
                    <p style='
                        margin: 0; 
                        color: #374151; /* Màu chữ xám đậm */
                        font-weight: 500; 
                        line-height: 1.6;
                        font-size: 0.95rem;
                    '>
                        {reason}
                    </p>
                </div>
                """, unsafe_allow_html=True)

        with col_metrics:
            # Tiêu đề được định dạng chuyên nghiệp hơn
            st.markdown("""
            <div style='display: flex; align-items: center; margin-bottom: 15px; padding-bottom: 5px; border-bottom: 2px solid #E5E7EB;'>
                <span style='font-size: 1.5rem; color: #1E3A8A; margin-right: 10px;'>⌕</span>
                <h4 style='color: #1F2937; margin: 0; font-weight: 700; font-size: 1.25rem;'>⚡️CHỈ SỐ CHUYÊN SÂU</h4>
            </div>
            """, unsafe_allow_html=True)

            details = recommendation['details']
            metrics_data = {
                "Tobin's Q": {"value": f"{details['Tobin_Q']:.3f}", "color": "#10B981"},  # Green
                "Health Score": {"value": f"{details['Health_Score']:.1f}/100", "color": "#F59E0B"},  # Orange
                "ROE": {"value": f"{details['ROE']:.2f}%", "color": "#3B82F6"},  # Blue
                "ROA": {"value": f"{details['ROA']:.2f}%", "color": "#10B981"},
                "CAR": {"value": f"{details['CAR']:.2f}%", "color": "#3B82F6"},
                "NPL": {"value": f"{details['NPL']:.2f}%", "color": "#EF4444"}  # Red for NPL (rủi ro)
            }

            # Áp dụng CSS Grid để chia thành 2 cột cho các thẻ metric
            st.markdown(f"""
            <style>
                .metric-grid-container {{
                    display: grid;
                    grid-template-columns: 1fr 1fr; /* Chia 2 cột đều nhau */
                    gap: 12px; /* Khoảng cách giữa các thẻ */
                    margin-top: 10px;
                }}
                .metric-card {{
                    background: #F9FAFB; /* Nền xám nhạt */
                    border-radius: 10px;
                    padding: 1.0rem;
                    box-shadow: 0 1px 3px rgba(0,0,0,0.08); /* Shadow tinh tế */
                    transition: transform 0.2s;
                    height: 100%; /* Đảm bảo chiều cao đồng nhất */
                }}
                .metric-card:hover {{
                    transform: translateY(-2px); /* Hiệu ứng hover nhẹ */
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                }}
                .metric-label {{
                    color: #4B5563; /* Xám trung tính */
                    font-size: 0.8rem;
                    margin: 0 0 5px 0;
                    font-weight: 500;
                }}
                .metric-value-display {{
                    font-size: 1.25rem;
                    font-weight: 800; /* Extra Bold */
                    margin: 0;
                }}
            </style>

            <div class="metric-grid-container">
            """, unsafe_allow_html=True)

            # Lặp qua dữ liệu và chèn vào Grid Container
            for key, data in metrics_data.items():
                st.markdown(f"""
                <div class="metric-card">
                    <p class="metric-label">{key}</p>
                    <p class="metric-value-display" style='color: {data['color']};'>
                        {data['value']}
                    </p>
                </div>
                """, unsafe_allow_html=True)

            # Đóng thẻ Grid Container
            st.markdown('</div>', unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# MODEL RESULTS (NÂNG CẤP GIAO DIỆN)
# -----------------------------------------------------------------------------
st.markdown("""
    <div style="text-align: center;">
        <h2 style="
            display: inline-block;
            color: #C5A059; 
            border-bottom: 2px solid #C5A059; 
            padding-bottom: 10px; 
            margin-bottom: 25px; 
            font-size: 1.8rem;
            font-weight: 700;
        ">
       🪶KẾT QUẢ MÔ HÌNH DỰ BÁO🪶 
        </h2>
    </div>
""", unsafe_allow_html=True)


main_tab1, main_tab2 = st.tabs(["🦾 Các mô hình Cơ sở (OLS/FEM/REM)", "🔔 Phân tích Chính (FGLS & ML)"])

# --- (NÂNG CẤP) TAB 2: PHÂN TÍCH CHÍNH (FGLS & ML) ---
with main_tab2:
    st.markdown('<div class="executive-card">', unsafe_allow_html=True)

    col_fgls, col_ml = st.columns([3, 2], gap="large")

    # Cột trái: FGLS và Kiểm định
    with col_fgls:
        st.markdown('<div class="accent-border-left">', unsafe_allow_html=True)
        st.subheader("📈 MÔ HÌNH TỐI ƯU (FGLS)")

        if isinstance(fgls_res, str):
            st.error(f"❌ {fgls_res}")
        else:
            fgls_r2 = fgls_res.rsquared_adj
            st.metric("R² Adjusted", f"{fgls_r2:.4f}")

            with st.expander("📋 Chi tiết hệ số FGLS", expanded=True):
                # === THAY ĐỔI: CHUYỂN FGLS SANG BẢNG PLOTLY ===
                st.plotly_chart(
                    create_fgls_summary_table(fgls_res, "Chi tiết hệ số FGLS"),
                    use_container_width=True
                )

            if st.button("🤖 AI Analysis", key="fgls_ai", use_container_width=True):
                with st.spinner("🧠 Processing..."):
                    explanation = get_ai_explanation("FGLS", str(fgls_res.summary()))
                    st.info(explanation)

        st.markdown("---")
        st.markdown("#### 🔍 Kiểm định chẩn đoán")
        test_df = pd.DataFrame({
            'Test': ['Hausman', 'Wald', 'Wooldridge'],
            'P-value': [f"{hausman_p:.4f}", f"{wald_p:.4f}", f"{wool_p:.4f}"],
            'Result': [
                'FEM' if hausman_p < 0.05 else 'REM',
                'FGLS' if wald_p < 0.05 else 'OLS',
                'FGLS' if wool_p < 0.05 else 'No AC'
            ]
        })
        # === THAY ĐỔI: CHUYỂN BẢNG KIỂM ĐỊNH SANG PLOTLY ===
        st.plotly_chart(
            create_plotly_table_from_df(test_df, "Kết quả Kiểm định Chẩn đoán", [100, 80, 80],
                                        highlight_pval_col='P-value'),
            use_container_width=True
        )

        st.markdown('</div>', unsafe_allow_html=True)

    # Cột phải: So sánh ML vs OLS
    with col_ml:
        st.markdown('<div class="accent-border-left">', unsafe_allow_html=True)
        st.subheader("🤖 SO SÁNH ML vs OLS")

        if ml_results:
            rmse_ols = ml_results.get('rmse_ols', np.nan)
            rmse_rf = ml_results.get('rmse_rf', np.nan)
            rmse_xgb = ml_results.get('rmse_xgb', np.nan)

            delta_rf = rmse_ols - rmse_rf if not np.isnan(rmse_ols) and not np.isnan(rmse_rf) else 0
            delta_xgb = rmse_ols - rmse_xgb if not np.isnan(rmse_ols) and not np.isnan(rmse_xgb) else 0

            st.metric("OLS RMSE", f"{rmse_ols:.4f}")
            st.metric("RandomForest RMSE", f"{rmse_rf:.4f}", delta=f"{delta_rf:.4f}", delta_color="inverse")
            st.metric("XGBoost RMSE", f"{rmse_xgb:.4f}", delta=f"{delta_xgb:.4f}", delta_color="inverse")

            st.markdown("---")
            st.markdown("#### 🎯 Feature Importance (Top 5)")

            # === THAY ĐỔI: CHUYỂN BẢNG FEATURE IMPORTANCE SANG PLOTLY ===
            df_feat_imp = ml_results['feature_importance'].head(5)
            st.plotly_chart(
                create_plotly_table_from_df(df_feat_imp, "Feature Importance (Top 5)", [120, 80]),
                use_container_width=True
            )
        else:
            st.error("❌ Không thể chạy ML")

        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


# --- (NÂNG CẤP) TAB 1: CÁC MÔ HÌNH CƠ SỞ (THAY THẾ TOÀN BỘ) ---
with main_tab1:
    st.markdown('<div class="executive-card">', unsafe_allow_html=True)

    # === PHẦN 1: MODEL COMPARISON CARDS (Trên cùng) ===
    st.markdown("### 🏆 Tổng Quan So Sánh")

    try:
        def get_f_stat(model_res):
            """Lấy F-statistic an toàn"""
            try: return model_res.f_statistic.stat
            except:
                try: return model_res.fvalue
                except: return 0

        def get_f_pval(model_res):
            """Lấy F p-value an toàn"""
            try: return model_res.f_statistic.pval
            except:
                try: return model_res.f_pvalue
                except: return 1

        metrics_data = {
            'Pooled OLS': {
                'r2': getattr(pooled_res, 'rsquared', 0),
                'r2_adj': getattr(pooled_res, 'rsquared', 0),  # Pooled không có adj, dùng rsquared
                'f_stat': get_f_stat(pooled_res),
                'p_value': get_f_pval(pooled_res)
            },
            'FEM': {
                'r2': getattr(fem_res, 'rsquared_within', 0),
                'r2_adj': getattr(fem_res, 'rsquared_overall', 0),
                'f_stat': get_f_stat(fem_res),
                'p_value': get_f_pval(fem_res)
            },
            'REM': {
                'r2': getattr(rem_res, 'rsquared_overall', 0),
                'r2_adj': getattr(rem_res, 'rsquared_between', 0),
                'f_stat': get_f_stat(rem_res),
                'p_value': get_f_pval(rem_res)
            }
        }

        # Tìm model tốt nhất (R² cao nhất)
        best_model = max(metrics_data.items(), key=lambda x: x[1]['r2_adj'])[0]

        # Hiển thị 3 cards ngang
        col1, col2, col3 = st.columns(3)

        for idx, (col, (model_name, metrics)) in enumerate(zip([col1, col2, col3], metrics_data.items())):
            with col:
                badge_html = ""
                card_style = "border: 2px solid #C0C0C0;"
                if model_name == best_model:
                    badge_html = '<span style="background:#10A37F;color:white;padding:2px 8px;border-radius:12px;font-size:10px;font-weight:700;margin-left:8px;">⭐ BEST</span>'
                    card_style = "border: 3px solid #D4AF37; box-shadow: 0 8px 25px rgba(212,175,55,0.3);"

                st.markdown(f"""
                <div style='background:white;padding:20px;border-radius:15px;{card_style}'>
                    <h4 style='color:#0A2540;margin:0;font-size:16px;font-weight:700;'>
                        {model_name} {badge_html}
                    </h4>
                    <div style='margin-top:15px;'>
                        <div style='display:flex;justify-content:space-between;margin:8px 0;'>
                            <span style='color:#666;font-size:13px;'>R² Adjusted:</span>
                            <span style='color:#0A2540;font-weight:700;font-size:14px;'>{metrics['r2_adj']:.4f}</span>
                        </div>
                        <div style='display:flex;justify-content:space-between;margin:8px 0;'>
                            <span style='color:#666;font-size:13px;'>F-statistic:</span>
                            <span style='color:#10A37F;font-weight:700;font-size:14px;'>{metrics['f_stat']:.2f}</span>
                        </div>
                        <div style='display:flex;justify-content:space-between;margin:8px 0;'>
                            <span style='color:#666;font-size:13px;'>P-value:</span>
                            <span style='color:{"#10A37F" if metrics["p_value"] < 0.05 else "#DC2626"};font-weight:700;font-size:14px;'>{metrics['p_value']:.4f}</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Lỗi hiển thị metrics: {e}")

    st.markdown("<div style='margin:30px 0;'></div>", unsafe_allow_html=True)

    # === PHẦN 2: DETAILED COMPARISON TABLE (Giữa) - PLOTLY VERSION ===
    st.markdown("### 🧐 Bảng So Sánh Chi Tiết Hệ Số")

    try:
        # === BƯỚC 1: KIỂM TRA MODEL HỢP LỆ ===
        models_dict = {'Pooled': pooled_res, 'FEM': fem_res, 'REM': rem_res}

        # Lọc chỉ giữ các model thành công (không phải string)
        valid_models = {}
        for name, model in models_dict.items():
            if isinstance(model, str):
                st.error(f"❌ **{name}**: {model}")
            elif hasattr(model, 'params'):
                valid_models[name] = model
            else:
                st.warning(f"⚠️ **{name}**: Model không hợp lệ")

        # Kiểm tra xem có đủ model để so sánh không
        if len(valid_models) < 2:
            st.warning("⚠️ Cần ít nhất 2 model để so sánh.")
        else:
            # === BƯỚC 2: LẤY DANH SÁCH BIẾN ===
            first_model = list(valid_models.values())[0]
            all_vars = list(first_model.params.index)

            # === BƯỚC 3: TẠO DICTIONARY DỮ LIỆU ===
            table_data = {'Biến': []}

            for model_name in valid_models.keys():
                table_data[f'{model_name}_Hệ số'] = []
                table_data[f'{model_name}_P-val'] = []

            # === BƯỚC 4: ĐIỀN DỮ LIỆU ===
            for var in all_vars:
                table_data['Biến'].append(var)
                for model_name, model_res in valid_models.items():
                    try:
                        coef = model_res.params[var]
                        pval = model_res.pvalues[var]
                        star = ' ★' if pval < 0.05 else ''
                        table_data[f'{model_name}_Hệ số'].append(f"{coef:.4f}{star}")
                        table_data[f'{model_name}_P-val'].append(f"{pval:.4f}")
                    except KeyError:
                        table_data[f'{model_name}_Hệ số'].append('—')
                        table_data[f'{model_name}_P-val'].append('—')

            # === BƯỚC 5: TẠO HEADER VÀ VALUES CHO PLOTLY ===
            # Tạo header động dựa trên số model có sẵn
            header_values = ['<b>Biến</b>']
            cell_values = [table_data['Biến']]
            column_widths = [100]

            for model_name in valid_models.keys():
                header_values.append(f'<b>🧐 {model_name}<br>Hệ số</b>')
                header_values.append('<b>P-value</b>')
                cell_values.append(table_data[f'{model_name}_Hệ số'])
                cell_values.append(table_data[f'{model_name}_P-val'])
                column_widths.extend([80, 70])

            # === BƯỚC 6: TẠO MÀU CHO CELLS ===
            n_rows = len(all_vars)

            # Màu nền xen kẽ cho tất cả cột
            base_fill = [['white' if i % 2 == 0 else '#F8F9FA' for i in range(n_rows)]]
            fill_colors = base_fill * len(cell_values)

            # Màu chữ
            font_colors = [['#0A2540'] * n_rows]  # Cột Biến

            for model_name in valid_models.keys():
                # Màu cho cột Hệ số
                font_colors.append(['#0A2540'] * n_rows)

                # Màu cho cột P-value (xanh nếu < 0.05, đỏ nếu > 0.05, xám nếu —)
                pval_colors = []
                for v in table_data[f'{model_name}_P-val']:
                    if '—' in str(v):
                        pval_colors.append('#999999')
                    else:
                        try:
                            pval_colors.append('#10A37F' if float(v) < 0.05 else '#DC2626')
                        except:
                            pval_colors.append('#999999')
                font_colors.append(pval_colors)

            # === BƯỚC 7: TẠO PLOTLY TABLE ===
            fig = go.Figure(data=[go.Table(
                columnwidth=column_widths,
                header=dict(
                    values=header_values,
                    fill_color='#0A2540',
                    font=dict(color='#D4AF37', size=12, family='Inter'),
                    align=['left'] + ['center'] * (len(header_values) - 1),
                    height=40,
                    line_color='#D4AF37',
                    line_width=2
                ),
                cells=dict(
                    values=cell_values,
                    fill_color=fill_colors,
                    font=dict(color=font_colors, size=12, family='Inter'),
                    align=['left'] + ['center'] * (len(cell_values) - 1),
                    height=35,
                    line_color='#E0E0E0',
                    line_width=1
                )
            )])

            # === BƯỚC 8: TÔ MÀU NỀN CHO P-VALUE < 0.05 ===
            fill_colors_list = list(fig.data[0].cells.fill.color)

            model_idx = 0
            for model_name in valid_models.keys():
                colors = []
                for row_idx, val in enumerate(table_data[f'{model_name}_P-val']):
                    base_color = 'white' if row_idx % 2 == 0 else '#F8F9FA'
                    try:
                        if float(val) < 0.05:
                            colors.append('#E8F4F8')  # Nền xanh nhạt
                        else:
                            colors.append(base_color)
                    except (ValueError, TypeError):
                        colors.append(base_color)

                # Index của cột P-value = 1 (Biến) + model_idx * 2 (Hệ số + P-val) + 1 (P-val)
                pval_col_idx = 1 + model_idx * 2 + 1
                fill_colors_list[pval_col_idx] = colors
                model_idx += 1

            fig.data[0].cells.fill.color = tuple(fill_colors_list)

            # === BƯỚC 9: UPDATE LAYOUT ===
            fig.update_layout(
                margin=dict(l=0, r=0, t=10, b=10),
                height=min(600, 40 + (n_rows * 35) + 30),
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family='Inter, sans-serif')
            )

            # === BƯỚC 10: HIỂN THỊ ===
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("""
            <div style='text-align:center;font-size:12px;color:#64748B;margin-top:10px;'>
                <b>★</b> = Có ý nghĩa thống kê (p < 0.05) • 
                <span style='color:#10A37F;font-weight:700;'>Xanh</span> = Signif. • 
                <span style='color:#DC2626;font-weight:700;'>Đỏ</span> = Not signif. • 
                <span style='background:#E8F4F8;padding:2px 6px;border-radius:4px;'>Nền xanh</span> = P-value < 0.05
            </div>
            """, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"❌ Lỗi tạo bảng so sánh: {e}")

        # Debug info
        with st.expander("🔍 Thông tin Debug"):
            st.write("**Trạng thái Models:**")
            for name, model in [('Pooled', pooled_res), ('FEM', fem_res), ('REM', rem_res)]:
                st.write(f"- **{name}**: {type(model).__name__}")
                if isinstance(model, str):
                    st.code(model, language='text')

            st.write("\n**Stack Trace:**")
            import traceback

            st.code(traceback.format_exc(), language='python')
        # Tô màu nền cho P-value < 0.05
        
        # 1. Lấy danh sách màu (dưới dạng tuple) và chuyển thành list để có thể sửa đổi
        fill_colors_list = list(fig.data[0].cells.fill.color) 
        
        for i, col_name in enumerate(['Pooled_P-val', 'FEM_P-val', 'REM_P-val']):
            colors = [] # Tạo mảng màu mới cho cột này
            for row_idx, val in enumerate(table_data[col_name]):
                # Lấy màu nền xen kẽ cơ bản
                base_color = 'white' if row_idx % 2 == 0 else '#F8F9FA'
                try:
                    if float(val) < 0.05:
                        colors.append('#E8F4F8') # Nền xanh nhạt (Có ý nghĩa)
                    else:
                        colors.append(base_color) # Giữ màu nền cơ bản
                except (ValueError, TypeError):
                    colors.append(base_color) # Giữ màu nền cơ bản nếu là '—'
            
            # 2. Sửa đổi danh sách con tại đúng vị trí
            # (index 2 cho Pooled, 4 cho FEM, 6 cho REM)
            fill_colors_list[i*2 + 2] = colors 

        # 3. Gán lại toàn bộ danh sách màu (dưới dạng tuple) đã được cập nhật
        fig.data[0].cells.fill.color = tuple(fill_colors_list)

        fig.update_layout(
            margin=dict(l=0, r=0, t=10, b=10),
            height=min(600, 40 + (len(all_vars) * 35) + 30),  # Tự động tính chiều cao, max 600
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter, sans-serif')
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div style='text-align:center;font-size:12px;color:#64748B;margin-top:10px;'>
            <b>★</b> = Có ý nghĩa thống kê (p < 0.05) • 
            <span style='color:#10A37F;font-weight:700;'>Xanh</span> = Signif. • 
            <span style='color:#DC2626;font-weight:700;'>Đỏ</span> = Not signif. • 
            <span style='background:#E8F4F8;padding:2px 6px;border-radius:4px;'>Nền xanh</span> = P-value < 0.05
        </div>
        """, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Lỗi tạo bảng so sánh: {e}")

    st.markdown("<div style='margin:30px 0;'></div>", unsafe_allow_html=True)

    # === PHẦN 3: CHI TIẾT TỪNG MÔ HÌNH - ENHANCED VERSION ===
    st.markdown("""
        <div style="text-align: center;">
            <h2 style="
                display: inline-block;
                color: #C5A059; 
                border-bottom: 2px solid #C5A059; 
                padding-bottom: 10px; 
                margin-bottom: 25px; 
                font-size: 1.8rem;
                font-weight: 700;
            ">
           🔭CHI TIẾT TỪNG MÔ HÌNH🔭 
            </h2>
        </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs([
        "📘 Pooled OLS",
        "📗 Fixed Effects (FEM)",
        "📙 Random Effects (REM)"
    ])

    with tab1:
        st.markdown('<div style="padding:20px;background:linear-gradient(135deg, #F8F9FA 0%, #FFFFFF 100%);border-radius:15px;border-left:5px solid #0A2540;">', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #D4AF37;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>R² Score</div>
                <div style='color:#0A2540;font-size:28px;font-weight:900;font-family:Playfair Display;'>{getattr(pooled_res, 'rsquared', 0):.4f}</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #10A37F;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>F-Statistic</div>
                <div style='color:#10A37F;font-size:28px;font-weight:900;font-family:Playfair Display;'>{get_f_stat(pooled_res):.2f}</div>
            </div>""", unsafe_allow_html=True)
        with col3:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #8B5CF6;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>Observations</div>
                <div style='color:#8B5CF6;font-size:28px;font-weight:900;font-family:Playfair Display;'>{int(pooled_res.nobs)}</div>
            </div>""", unsafe_allow_html=True)
        with col4:
            p_val = get_f_pval(pooled_res); color = '#10A37F' if p_val < 0.05 else '#DC2626'
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid {color};box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>P-Value</div>
                <div style='color:{color};font-size:28px;font-weight:900;font-family:Playfair Display;'>{p_val:.4f}</div>
            </div>""", unsafe_allow_html=True)
        st.markdown("<div style='margin:20px 0;'></div>", unsafe_allow_html=True)
        with st.expander("👉 Xem chi tiết regression output", expanded=True):
            st.plotly_chart(create_model_summary_table(pooled_res, "Chi tiết Pooled OLS"), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div style="padding:20px;background:linear-gradient(135deg, #F8F9FA 0%, #FFFFFF 100%);border-radius:15px;border-left:5px solid #10A37F;">', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #D4AF37;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>R² Within</div>
                <div style='color:#0A2540;font-size:28px;font-weight:900;font-family:Playfair Display;'>{getattr(fem_res, 'rsquared_within', 0):.4f}</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #10A37F;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>F-Statistic</div>
                <div style='color:#10A37F;font-size:28px;font-weight:900;font-family:Playfair Display;'>{get_f_stat(fem_res):.2f}</div>
            </div>""", unsafe_allow_html=True)
        with col3:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #8B5CF6;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>Entities</div>
                <div style='color:#8B5CF6;font-size:28px;font-weight:900;font-family:Playfair Display;'>{fem_res.entity_info.total}</div>
            </div>""", unsafe_allow_html=True)
        with col4:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #F59E0B;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>R² Overall</div>
                <div style='color:#F59E0B;font-size:28px;font-weight:900;font-family:Playfair Display;'>{getattr(fem_res, 'rsquared_overall', 0):.4f}</div>
            </div>""", unsafe_allow_html=True)
        st.markdown("<div style='margin:20px 0;'></div>", unsafe_allow_html=True)
        with st.expander("👉 Xem chi tiết regression output", expanded=True):
            st.plotly_chart(create_model_summary_table(fem_res, "Chi tiết Fixed Effects (FEM)"), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div style="padding:20px;background:linear-gradient(135deg, #F8F9FA 0%, #FFFFFF 100%);border-radius:15px;border-left:5px solid #8B5CF6;">', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #D4AF37;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>R² Overall</div>
                <div style='color:#0A2540;font-size:28px;font-weight:900;font-family:Playfair Display;'>{getattr(rem_res, 'rsquared_overall', 0):.4f}</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #10A37F;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>F-Statistic</div>
                <div style='color:#10A37F;font-size:28px;font-weight:900;font-family:Playfair Display;'>{get_f_stat(rem_res):.2f}</div>
            </div>""", unsafe_allow_html=True)
        with col3:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #8B5CF6;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>Time Periods</div>
                <div style='color:#8B5CF6;font-size:28px;font-weight:900;font-family:Playfair Display;'>{rem_res.time_info.total}</div>
            </div>""", unsafe_allow_html=True)
        with col4:
            st.markdown(f"""<div style='background:white;padding:15px;border-radius:12px;border:2px solid #F59E0B;box-shadow:0 4px 12px rgba(0,0,0,0.08);text-align:center;'>
                <div style='color:#64748B;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>R² Between</div>
                <div style='color:#F59E0B;font-size:28px;font-weight:900;font-family:Playfair Display;'>{getattr(rem_res, 'rsquared_between', 0):.4f}</div>
            </div>""", unsafe_allow_html=True)
        st.markdown("<div style='margin:20px 0;'></div>", unsafe_allow_html=True)
        with st.expander("👉 Xem chi tiết regression output", expanded=True):
            st.plotly_chart(create_model_summary_table(rem_res, "Chi tiết Random Effects (REM)"), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
# -----------------------------------------------------------------------------
# 🤖 FLOATING AI CHATBOT (LUÔN HIỂN THỊ Ở GÓC PHẢI)
# -----------------------------------------------------------------------------

# Render floating chatbot (không cần section riêng, nó sẽ float)
# Render chatbot UI
ai_chatbot.render_chatbot_ui(
    df_final=df_final,
    health_scored=health_scored,
    risk_return_classified=risk_return_classified,
    selected_bank=global_bank_filter
)
# -----------------------------------------------------------------------------
# FOOTER (GIỮ NGUYÊN)
# -----------------------------------------------------------------------------
st.markdown("---")
st.markdown("""
<div style='text-align: center; padding: 2rem 0 1rem 0; color: #64748B;'>
    <p style='font-size: 0.95rem; font-weight: 600; margin-bottom: 0.5rem;'>
        🏛️ Banking Analytics Platform - Executive Edition
    </p>
    <p style='font-size: 0.85rem;'>
        Powered by Streamlit • vnstock • Panel Data Econometrics • Machine Learning
    </p>
    <p style='font-size: 0.8rem; margin-top: 0.5rem;'>
        © 2024 All Rights Reserved
    </p>
</div>
""", unsafe_allow_html=True)