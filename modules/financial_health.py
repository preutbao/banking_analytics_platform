# File: modules/financial_health.py
"""
Module phân tích sức khỏe tài chính ngân hàng
Tính toán các chỉ số: CAR, NPL, LDR, NIM, ROE, ROA, CIR, Liquidity
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


# ============================================================================
# PHẦN 1: TÍNH TOÁN CÁC CHỈ SỐ SỨC KHỎE TÀI CHÍNH
# ============================================================================

def calculate_financial_health_metrics(df_final):
    """
    Tính toán các chỉ số sức khỏe tài chính cho từng ngân hàng

    Input: df_final - DataFrame chứa dữ liệu đã xử lý
    Output: DataFrame với các chỉ số sức khỏe
    """

    # Lấy dữ liệu mới nhất của mỗi ngân hàng
    df = df_final.copy()

    # Xác định cột thời gian
    time_col = 'year' if 'year' in df.columns else 'range'

    # Lấy dữ liệu gần nhất
    latest_data = df.sort_values(time_col).groupby('nganhang').tail(1).copy()

    health_metrics = pd.DataFrame()
    health_metrics['Bank'] = latest_data['nganhang']

    # === 1. CAPITAL ADEQUACY (Đủ vốn) ===
    # CAR = Equity / Total Assets * 100
    if 'equityOnTotalAsset' in latest_data.columns:
        health_metrics['CAR'] = latest_data['equityOnTotalAsset'].values * 100
    else:
        health_metrics['CAR'] = np.nan

    # === 2. ASSET QUALITY (Chất lượng tài sản) ===
    # NPL Ratio = Bad Debt / Total Loans * 100
    if 'badDebtPercentage' in latest_data.columns:
        health_metrics['NPL'] = latest_data['badDebtPercentage'].values
    else:
        health_metrics['NPL'] = np.nan

    # === 3. LIQUIDITY (Thanh khoản) ===
    # LDR = Loans / Deposits * 100
    if 'loanOnDeposit' in latest_data.columns:
        health_metrics['LDR'] = latest_data['loanOnDeposit'].values * 100
    else:
        health_metrics['LDR'] = np.nan

    # Liquidity Ratio
    if 'liquidityOnLiability' in latest_data.columns:
        health_metrics['Liquidity'] = latest_data['liquidityOnLiability'].values * 100
    else:
        health_metrics['Liquidity'] = np.nan

    # === 4. PROFITABILITY (Khả năng sinh lời) ===
    # ROE
    if 'roe' in latest_data.columns:
        health_metrics['ROE'] = latest_data['roe'].values * 100
    else:
        health_metrics['ROE'] = np.nan

    # ROA
    if 'roa' in latest_data.columns:
        health_metrics['ROA'] = latest_data['roa'].values * 100
    else:
        health_metrics['ROA'] = np.nan

    # NIM (Net Interest Margin)
    if 'interestMargin' in latest_data.columns:
        health_metrics['NIM'] = latest_data['interestMargin'].values * 100
    else:
        health_metrics['NIM'] = np.nan

    # === 5. EFFICIENCY (Hiệu quả) ===
    # CIR = Cost / Income * 100
    if 'costToIncome' in latest_data.columns:
        health_metrics['CIR'] = latest_data['costToIncome'].values * 100
    else:
        health_metrics['CIR'] = np.nan

    # === 6. GROWTH (Tăng trưởng) ===
    if 'GROWTH' in latest_data.columns:
        health_metrics['Growth'] = latest_data['GROWTH'].values
    else:
        health_metrics['Growth'] = np.nan

    # === 7. VALUATION (Định giá) ===
    if 'Tobin_Q' in latest_data.columns:
        health_metrics['Tobin_Q'] = latest_data['Tobin_Q'].values
    else:
        health_metrics['Tobin_Q'] = np.nan

    if 'priceToBook' in latest_data.columns:
        health_metrics['P/B'] = latest_data['priceToBook'].values
    else:
        health_metrics['P/B'] = np.nan

    if 'priceToEarning' in latest_data.columns:
        health_metrics['P/E'] = latest_data['priceToEarning'].values
    else:
        health_metrics['P/E'] = np.nan

    return health_metrics


# ============================================================================
# PHẦN 2: HỆ THỐNG SCORING VÀ RANKING
# ============================================================================

def calculate_health_score(health_metrics):
    """
    Tính điểm sức khỏe tổng thể (0-100) dựa trên các chỉ số

    Trọng số:
    - Capital Adequacy: 20%
    - Asset Quality: 25%
    - Liquidity: 15%
    - Profitability: 25%
    - Efficiency: 15%
    """

    df = health_metrics.copy()

    # Hàm chuẩn hóa điểm (0-100)
    def normalize_score(value, optimal, direction='higher'):
        """
        direction: 'higher' = cao hơn tốt hơn, 'lower' = thấp hơn tốt hơn
        """
        if pd.isna(value):
            return 0

        if direction == 'higher':
            # Càng cao càng tốt
            score = min(100, (value / optimal) * 100)
        else:
            # Càng thấp càng tốt
            score = max(0, 100 - (value / optimal) * 100)

        return max(0, min(100, score))

    # === TÍNH ĐIỂM TỪNG CHỈ SỐ ===

    # 1. Capital Adequacy (20%)
    # CAR tốt: > 12%, tối ưu: 15%
    df['CAR_Score'] = df['CAR'].apply(lambda x: normalize_score(x, 15, 'higher'))

    # 2. Asset Quality (25%)
    # NPL tốt: < 3%, tối ưu: 1%
    df['NPL_Score'] = df['NPL'].apply(lambda x: normalize_score(x, 3, 'lower'))

    # 3. Liquidity (15%)
    # LDR tốt: 70-85%, tối ưu: 75%
    def ldr_score(ldr):
        if pd.isna(ldr):
            return 0
        if 70 <= ldr <= 85:
            return 100
        elif ldr < 70:
            return (ldr / 70) * 100
        else:
            return max(0, 100 - ((ldr - 85) / 15) * 50)

    df['LDR_Score'] = df['LDR'].apply(ldr_score)

    # 4. Profitability (25%)
    # ROE tốt: > 15%, ROA tốt: > 1%
    df['ROE_Score'] = df['ROE'].apply(lambda x: normalize_score(x, 20, 'higher'))
    df['ROA_Score'] = df['ROA'].apply(lambda x: normalize_score(x, 2, 'higher'))
    df['Profitability_Score'] = (df['ROE_Score'] * 0.6 + df['ROA_Score'] * 0.4)

    # 5. Efficiency (15%)
    # CIR tốt: < 45%, tối ưu: 35%
    df['CIR_Score'] = df['CIR'].apply(lambda x: normalize_score(x, 45, 'lower'))

    # === TÍNH TỔNG ĐIỂM (WEIGHTED AVERAGE) ===
    df['Health_Score'] = (
            df['CAR_Score'] * 0.20 +
            df['NPL_Score'] * 0.25 +
            df['LDR_Score'] * 0.15 +
            df['Profitability_Score'] * 0.25 +
            df['CIR_Score'] * 0.15
    )

    # Xếp hạng
    df['Rank'] = df['Health_Score'].rank(ascending=False, method='min').astype(int)

    # Phân loại
    def classify_health(score):
        if score >= 80:
            return '⭐ Xuất sắc'
        elif score >= 70:
            return '✅ Tốt'
        elif score >= 60:
            return '⚠️ Trung bình'
        else:
            return '❌ Cần cải thiện'

    df['Classification'] = df['Health_Score'].apply(classify_health)

    return df


# ============================================================================
# PHẦN 3: BIỂU ĐỒ TRỰC QUAN
# ============================================================================
import plotly.graph_objects as go
import pandas as pd


def create_radar_chart(health_metrics, bank_name):
    """
    Tạo biểu đồ radar cho 1 ngân hàng cụ thể - Phiên bản WOW MAX với màu động
    """

    # --- ĐỊNH NGHĨA MÀU SẮC DỰA TRÊN HEALTH SCORE ---
    bank_data = health_metrics[health_metrics['Bank'] == bank_name].iloc[0]
    overall_health_score = bank_data.get('Health_Score', 0)

    # Logic chọn màu sắc động
    if overall_health_score >= 70:
        # Xanh lá cây - Tốt
        PRIMARY_COLOR_DARK = 'rgba(29, 131, 72, 0.8)'  # Dark Green
        PRIMARY_COLOR_LIGHT = 'rgba(29, 131, 72, 0.25)'  # Light Green (fill)
        SCORE_HIGHLIGHT_COLOR = '#1D8348'  # Để dùng cho tiêu đề Plotly nếu cần
    elif overall_health_score >= 40:
        # Vàng cam - Trung bình
        PRIMARY_COLOR_DARK = 'rgba(215, 110, 0, 0.8)'  # Dark Orange
        PRIMARY_COLOR_LIGHT = 'rgba(215, 110, 0, 0.25)'  # Light Orange (fill)
        SCORE_HIGHLIGHT_COLOR = '#D76E00'
    else:
        # Đỏ - Cảnh báo
        PRIMARY_COLOR_DARK = 'rgba(203, 36, 49, 0.8)'  # Dark Red
        PRIMARY_COLOR_LIGHT = 'rgba(203, 36, 49, 0.25)'  # Light Red (fill)
        SCORE_HIGHLIGHT_COLOR = '#CB2431'

    # Màu nền và lưới (giữ cố định)
    PLOT_BG_COLOR = '#FFFFFF'
    RADIAL_GRID_COLOR = '#E0E0E0'
    ANGULAR_GRID_COLOR = '#CCCCCC'

    # Font và màu chữ
    FONT_FAMILY = 'Inter, sans-serif'
    CATEGORY_FONT_COLOR = '#1A1A1A'
    TICK_FONT_COLOR = '#6B7280'

    # Các chỉ số để hiển thị (đã có scoring) - Với tên thân thiện hơn
    categories = ['VỐN (CAR)', 'TÀI SẢN (NPL)', 'THANH KHOẢN (LDR)', 'SINH LỜI (ROE/ROA)', 'HIỆU QUẢ (CIR)']

    values = [
        bank_data.get('CAR_Score', 0),
        bank_data.get('NPL_Score', 0),
        bank_data.get('LDR_Score', 0),
        bank_data.get('Profitability_Score', 0),
        bank_data.get('CIR_Score', 0)
    ]

    values.append(values[0])
    categories.append(categories[0])

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name=bank_name,
        line=dict(
            color=PRIMARY_COLOR_DARK,
            width=4,
            shape='linear'
        ),
        fillcolor=PRIMARY_COLOR_LIGHT,
        opacity=1,
        marker=dict(
            size=10,
            symbol='circle',
            color=PRIMARY_COLOR_DARK,
            line=dict(width=2, color=PLOT_BG_COLOR)
        ),
        hovertemplate='<b>%{theta}</b>: %{r:.1f} điểm<extra></extra>'
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(size=11, color=TICK_FONT_COLOR, family=FONT_FAMILY),
                gridcolor=RADIAL_GRID_COLOR,
                linecolor=RADIAL_GRID_COLOR,
                showline=True,
                ticks='outside'
            ),
            angularaxis=dict(
                tickfont=dict(size=13, color=CATEGORY_FONT_COLOR, family=FONT_FAMILY, weight='bold'),
                linewidth=2,
                linecolor=ANGULAR_GRID_COLOR,
                gridcolor=ANGULAR_GRID_COLOR
            ),
            bgcolor=PLOT_BG_COLOR
        ),
        showlegend=False,
        title={
            'text': f'<b>SỨC KHỎE TÀI CHÍNH: {bank_name}</b>',
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'y': 0.95,
            'font': {'size': 20, 'color': SCORE_HIGHLIGHT_COLOR, 'family': FONT_FAMILY, 'weight': 'bold'}
        },
        height=480,
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family=FONT_FAMILY, color='#1E293B'),
        margin=dict(t=80, b=50, l=50, r=50),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family=FONT_FAMILY)
    )

    return fig

def create_heatmap_comparison(health_metrics_scored):
    """
    Tạo heatmap so sánh các ngân hàng - PHIÊN BẢN ĐẸP NHẤT
    """

    df = health_metrics_scored.copy()

    # === CHỌN CÁC CHỈ SỐ QUAN TRỌNG ===
    metrics_to_show = ['CAR', 'NPL', 'LDR', 'ROE', 'ROA', 'CIR', 'NIM', 'Tobin_Q']

    # Lọc các cột có dữ liệu
    available_metrics = [m for m in metrics_to_show if m in df.columns and not df[m].isna().all()]

    if not available_metrics:
        # Return empty figure nếu không có dữ liệu
        fig = go.Figure()
        fig.add_annotation(
            text="⚠️ Không có dữ liệu để hiển thị",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=16, color='#64748B')
        )
        return fig

    # Sắp xếp theo Health_Score
    df_sorted = df.sort_values('Health_Score', ascending=False)

    # Ép kiểu và xử lý NaN
    df_numeric = df_sorted[available_metrics].apply(pd.to_numeric, errors='coerce')
    df_numeric = df_numeric.fillna(0)

    heatmap_data = df_numeric.values
    banks = df_sorted['Bank'].values

    # === CHUẨN HÓA DỮ LIỆU (Min-Max Scaling) ===
    from sklearn.preprocessing import MinMaxScaler

    if heatmap_data.shape[0] > 0 and heatmap_data.shape[1] > 0:
        try:
            scaler = MinMaxScaler(feature_range=(0, 100))
            heatmap_normalized = scaler.fit_transform(heatmap_data.T).T
        except:
            heatmap_normalized = heatmap_data
    else:
        return None

    # === TẠO TEXT ANNOTATIONS (Giá trị gốc) ===
    text_data = []
    for i in range(len(banks)):
        row_text = []
        for j, metric in enumerate(available_metrics):
            value = heatmap_data[i, j]
            # Format dựa trên loại chỉ số
            if metric in ['ROE', 'ROA', 'CIR', 'NIM', 'LDR', 'CAR']:
                row_text.append(f'<b>{value:.1f}%</b>')
            elif metric == 'NPL':
                row_text.append(f'<b>{value:.2f}%</b>')
            else:
                row_text.append(f'<b>{value:.2f}</b>')
        text_data.append(row_text)

    # === COLORSCALE GRADIENT 6 BƯỚC ===
    colorscale = [
        [0.0, '#FEE2E2'],  # Đỏ nhạt (Bad)
        [0.2, '#FED7AA'],  # Cam nhạt (Poor)
        [0.4, '#FEF3C7'],  # Vàng nhạt (Fair)
        [0.6, '#D1FAE5'],  # Xanh lá nhạt (Good)
        [0.8, '#A7F3D0'],  # Xanh lá (Very Good)
        [1.0, '#10B981']  # Xanh lá đậm (Excellent)
    ]

    # === HEATMAP CHÍNH ===
    fig = go.Figure(data=go.Heatmap(
        z=heatmap_normalized,
        x=[metric.replace('_', ' ').upper() for metric in available_metrics],
        y=banks,
        text=text_data,
        texttemplate='%{text}',
        textfont=dict(
            size=11,
            color='#1E293B',
            family='Inter, sans-serif',
            weight='bold'  # 'bold' là chuỗi hợp lệ
        ),
        colorscale=colorscale,
        showscale=True,
        colorbar=dict(
            title=dict(
                text='<b>Mức độ</b>',
                font=dict(size=13, color='#475569', family='Inter'),
                side='right'
            ),
            tickvals=[0, 20, 40, 60, 80, 100],
            ticktext=[
                'Rất thấp',
                'Thấp',
                'TB-',
                'TB+',
                'Cao',
                'Rất cao'
            ],
            tickfont=dict(size=11, color='#64748B'),
            thickness=22,
            len=0.75,
            x=1.02,
            bgcolor='rgba(255, 255, 255, 0.9)',
            bordercolor='#CBD5E1',
            borderwidth=2,
            outlinecolor='#CBD5E1',
            outlinewidth=1
        ),
        hovertemplate='<b>%{y}</b><br>' +
                      '%{x}<br>' +
                      'Giá trị: <b>%{text}</b><br>' +
                      'Chuẩn hóa: <b>%{z:.1f}</b>' +
                      '<extra></extra>',
        xgap=3,  # Khoảng cách giữa các cột
        ygap=3,  # Khoảng cách giữa các hàng
        hoverongaps=False
    ))

    # === LAYOUT SETTINGS ===
    fig.update_layout(
        title={
            'text': '<b style="background: linear-gradient(135deg, #DC2626 0%, #F59E0B 50%, #10B981 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">🔥 Ma trận So sánh Chỉ số Tài chính</b>',
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'y': 0.98,
            'font': {
                'size': 22,
                'family': 'Inter, sans-serif'
            }
        },
        xaxis=dict(
            title='',
            tickfont=dict(
                size=12,
                color='#475569',
                family='Inter',
                weight=600
            ),
            tickangle=-45,
            side='bottom',
            showgrid=False,
            showline=True,
            linewidth=2,
            linecolor='#CBD5E1'
        ),
        yaxis=dict(
            title='',
            tickfont=dict(
                size=12,
                color='#1E293B',
                family='Inter',
                weight=500
            ),
            showgrid=False,
            showline=True,
            linewidth=2,
            linecolor='#CBD5E1'
        ),
        height=max(500, len(banks) * 45),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#FFFFFF',
        margin=dict(l=10, r=130, t=100, b=130),
        hoverlabel=dict(
            bgcolor='rgba(255, 255, 255, 0.98)',
            font_size=13,
            font_family='Inter',
            bordercolor='#E2E8F0',
            align='left'
        ),
        font=dict(family='Inter, sans-serif', color='#1E293B')
    )

    # === THÊM GRID LINES (Tạo hiệu ứng lưới) ===
    # Vertical lines
    for i in range(len(available_metrics) + 1):
        fig.add_shape(
            type='line',
            x0=i - 0.5, x1=i - 0.5,
            y0=-0.5, y1=len(banks) - 0.5,
            line=dict(color='#E2E8F0', width=1),
            layer='below'
        )

    # Horizontal lines
    for i in range(len(banks) + 1):
        fig.add_shape(
            type='line',
            x0=-0.5, x1=len(available_metrics) - 0.5,
            y0=i - 0.5, y1=i - 0.5,
            line=dict(color='#E2E8F0', width=1),
            layer='below'
        )

    return fig

import math  # <--- Thêm dòng này lên đầu file của bạn
# ... code khác ...
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import math

def create_ranking_chart(health_metrics_scored):
    """
    Tạo biểu đồ xếp hạng phong cách "Lollipop Art" (Infographic Style)
    Đã tối ưu code để đảm bảo không lỗi.
    """
    # 1. KIỂM TRA DỮ LIỆU AN TOÀN
    if not isinstance(health_metrics_scored, pd.DataFrame) or 'Health_Score' not in health_metrics_scored.columns:
        # Trả về biểu đồ trống nếu dữ liệu lỗi
        fig = go.Figure()
        fig.add_annotation(text="Không có dữ liệu để hiển thị", showarrow=False)
        return fig

    # 2. CHUẨN BỊ DỮ LIỆU
    df = health_metrics_scored.sort_values('Health_Score', ascending=False).copy()
    df = df.reset_index(drop=True)
    df['Rank'] = df.index + 1

    total_banks = len(df)
    mid_point = math.ceil(total_banks / 2)

    # Chia đôi & Đảo ngược (Để Top 1 nằm trên cùng)
    # Lưu ý logic: Cột trái lấy nửa đầu, cột phải lấy nửa sau.
    left_data = df.iloc[:mid_point].iloc[::-1]
    right_data = df.iloc[mid_point:].iloc[::-1]

    # 3. CẤU HÌNH MÀU SẮC
    def get_colors(score):
        if score >= 80: return '#059669' # Emerald (Xanh ngọc)
        elif score >= 70: return '#2563EB' # Royal Blue (Xanh hoàng gia)
        elif score >= 60: return '#D97706' # Amber (Vàng hổ phách)
        elif score >= 50: return '#EA580C' # Orange (Cam cháy)
        else: return '#DC2626' # Red (Đỏ)

    def get_rank_color(rank):
        if rank == 1: return '#FFD700', 'white' # Gold
        if rank == 2: return '#94A3B8', 'white' # Silver
        if rank == 3: return '#B45309', 'white' # Bronze
        return '#F1F5F9', '#64748B' # Rank thường (Xám nhạt)

    # 4. KHỞI TẠO FIGURE (2 CỘT)
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=(f"💎 TOP DẪN ĐẦU", f"🚀 TOP TIỀM NĂNG"),
        horizontal_spacing=0.15,
        shared_yaxes=False
    )

    # 5. HÀM VẼ (Helper)
    def add_traces(data, col_idx):
        if data.empty: return

        y_vals = data['Bank']
        x_vals = data['Health_Score']
        ranks = data['Rank']

        # Lấy list màu tương ứng cho từng dòng
        bar_colors = [get_colors(s) for s in x_vals]
        rank_configs = [get_rank_color(r) for r in ranks]
        rank_bg_colors = [c[0] for c in rank_configs]
        rank_txt_colors = [c[1] for c in rank_configs]

        # A. VẼ THANH NỀN (Background Track - Màu xám rất nhạt)
        fig.add_trace(go.Bar(
            x=[110] * len(data), # Dài hơn 100 chút
            y=y_vals,
            orientation='h',
            marker=dict(color='#F8FAFC', line=dict(width=0)),
            width=0.8,
            hoverinfo='skip',
            showlegend=False
        ), row=1, col=col_idx)

        # B. VẼ "CÂY KẸO" (LOLLIPOP STICK) - Dùng Bar mỏng
        fig.add_trace(go.Bar(
            x=x_vals,
            y=y_vals,
            orientation='h',
            marker=dict(color=bar_colors, opacity=0.8),
            width=0.1, # Rất mỏng để giống cái que
            hoverinfo='skip',
            showlegend=False
        ), row=1, col=col_idx)

        # C. VẼ "ĐẦU KẸO" (LOLLIPOP HEAD) - Hình tròn chứa điểm
        fig.add_trace(go.Scatter(
            x=x_vals,
            y=y_vals,
            mode='markers+text',
            marker=dict(
                color='white',
                size=30,
                line=dict(color=bar_colors, width=3) # Viền màu theo điểm
            ),
            text=[f"{x:.0f}" for x in x_vals], # Điểm số tròn trịa
            textfont=dict(color=bar_colors, size=11, weight='bold'),
            hoverinfo='text',
            hovertemplate="<b>%{y}</b><br>Điểm: %{x:.2f}<extra></extra>",
            showlegend=False
        ), row=1, col=col_idx)

        # D. VẼ HUY HIỆU RANK (RANK BADGE) - Bên trái trục Y
        # Trick: Vẽ tại toạ độ âm (ví dụ -15)
        fig.add_trace(go.Scatter(
            x=[-15] * len(data),
            y=y_vals,
            mode='markers+text',
            marker=dict(
                color=rank_bg_colors,
                size=22,
                symbol='square', # Hình vuông bo góc (hoặc circle)
            ),
            text=ranks,
            textfont=dict(color=rank_txt_colors, size=10, weight='bold'),
            hoverinfo='skip',
            showlegend=False
        ), row=1, col=col_idx)

    # 6. THỰC THI VẼ
    add_traces(left_data, 1)
    if not right_data.empty:
        add_traces(right_data, 2)

    # 7. TINH CHỈNH LAYOUT CUỐI CÙNG
    fig.update_layout(
        height=600, # Chiều cao
        margin=dict(l=10, r=10, t=50, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Inter, sans-serif", color="#334155"),
        barmode='overlay' # Quan trọng để vẽ chồng lên nhau
    )

    # Ẩn trục và set range để hiển thị đủ Rank Badge
    for axis in ['xaxis1', 'xaxis2']:
        # Range từ -25 (để chứa Rank Badge) đến 120 (để chứa thanh bar nền)
        fig.layout[axis].update(showgrid=False, visible=False, range=[-25, 120])

    for axis in ['yaxis1', 'yaxis2']:
        fig.layout[axis].update(
            showgrid=False,
            showline=False,
            # Chỉnh font tên ngân hàng
            tickfont=dict(size=12, weight='bold', color="#1E293B"),
            ticksuffix="   "
        )

    return fig

    # === MAIN BAR (với gradient và viền) ===
    fig.add_trace(go.Bar(
        x=df['Health_Score'],
        y=df['Bank'],
        orientation='h',
        marker=dict(
            color=colors,
            line=dict(color='#FFFFFF', width=3),  # Viền trắng dày
            opacity=0.95,
            # Gradient pattern (subtle)
            pattern=dict(
                shape="",
                solidity=0.3
            )
        ),
        text=[f'<b>{score:.1f}</b>' for score in df['Health_Score']],
        textposition='outside',
        textfont=dict(
            size=13,
            color='#0F172A',
            family='Inter, sans-serif',
            weight='bold'
        ),
        hovertemplate='<b>%{y}</b><br>' +
                      'Điểm Sức khỏe: <b>%{x:.1f}</b>/100<br>' +
                      'Xếp hạng: <b>#%{customdata}</b>' +
                      '<extra></extra>',
        customdata=df['Rank'],
        showlegend=False
    ))

    # === VÙNG PHÂN LOẠI (Background Zones) ===
    # Excellent Zone (85-100)
    fig.add_vrect(
        x0=85, x1=105,
        fillcolor='#D1FAE5',
        opacity=0.2,
        layer='below',
        line_width=0
    )

    # Very Good Zone (80-85)
    fig.add_vrect(
        x0=80, x1=85,
        fillcolor='#A7F3D0',
        opacity=0.15,
        layer='below',
        line_width=0
    )

    # Good Zone (70-80)
    fig.add_vrect(
        x0=70, x1=80,
        fillcolor='#DBEAFE',
        opacity=0.15,
        layer='below',
        line_width=0
    )

    # Fair Zone (60-70)
    fig.add_vrect(
        x0=60, x1=70,
        fillcolor='#FEF3C7',
        opacity=0.15,
        layer='below',
        line_width=0
    )

    # Poor Zone (50-60)
    fig.add_vrect(
        x0=50, x1=60,
        fillcolor='#FED7AA',
        opacity=0.15,
        layer='below',
        line_width=0
    )

    # Bad Zone (0-50)
    fig.add_vrect(
        x0=0, x1=50,
        fillcolor='#FEE2E2',
        opacity=0.15,
        layer='below',
        line_width=0
    )

    # === ĐƯỜNG CHUẨN (Reference Lines) ===
    annotations = []

    # Line 85: Excellent
    fig.add_vline(
        x=85,
        line_dash='dash',
        line_color='#059669',
        line_width=2,
        opacity=0.6
    )
    annotations.append(
        dict(
            x=85, y=1.07,
            text='<b>Xuất sắc</b>',
            showarrow=False,
            xref='x', yref='paper',
            font=dict(size=10, color='#059669', weight='bold'),
            xanchor='center'
        )
    )

    # Line 80: Very Good
    fig.add_vline(
        x=80,
        line_dash='dash',
        line_color='#10B981',
        line_width=2,
        opacity=0.5
    )
    annotations.append(
        dict(
            x=80, y=1.07,
            text='<b>Rất tốt</b>',
            showarrow=False,
            xref='x', yref='paper',
            font=dict(size=10, color='#10B981', weight='bold'),
            xanchor='center'
        )
    )

    # Line 70: Good
    fig.add_vline(
        x=70,
        line_dash='dash',
        line_color='#3B82F6',
        line_width=2,
        opacity=0.5
    )
    annotations.append(
        dict(
            x=70, y=1.07,
            text='<b>Tốt</b>',
            showarrow=False,
            xref='x', yref='paper',
            font=dict(size=10, color='#3B82F6', weight='bold'),
            xanchor='center'
        )
    )

    # Line 60: Fair
    fig.add_vline(
        x=60,
        line_dash='dash',
        line_color='#F59E0B',
        line_width=2,
        opacity=0.5
    )
    annotations.append(
        dict(
            x=60, y=1.07,
            text='<b>Trung bình</b>',
            showarrow=False,
            xref='x', yref='paper',
            font=dict(size=10, color='#F59E0B', weight='bold'),
            xanchor='center'
        )
    )

    # === LAYOUT SETTINGS ===
    fig.update_layout(
        title={
            'text': '<b style="background: linear-gradient(135deg, #1E40AF 0%, #3B82F6 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">🏆 Bảng Xếp hạng Sức khỏe Tài chính</b>',
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'y': 0.98,
            'font': {
                'size': 22,
                'family': 'Inter, sans-serif'
            }
        },
        xaxis=dict(
            title=dict(
                text='<b>Điểm Sức khỏe Tài chính (0-100)</b>',
                font=dict(size=13, color='#475569', family='Inter')
            ),
            range=[0, 105],
            tickfont=dict(size=11, color='#64748B'),
            gridcolor='rgba(148, 163, 184, 0.15)',
            gridwidth=1,
            showline=True,
            linewidth=2,
            linecolor='#CBD5E1',
            zeroline=False
        ),
        yaxis=dict(
            title='',
            tickfont=dict(size=12, color='#1E293B', family='Inter', weight=500),  # Đã sửa: Bỏ dấu ngoặc kép
            showgrid=False,
            showline=False
        ),
        annotations=annotations,
        height=max(450, len(df) * 40),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(248, 250, 252, 0.5)',
        margin=dict(l=10, r=120, t=100, b=60),
        hovermode='y unified',
        hoverlabel=dict(
            bgcolor='rgba(255, 255, 255, 0.98)',
            font_size=13,
            font_family='Inter',
            bordercolor='#E2E8F0',
            align='left'
        ),
        font=dict(family='Inter, sans-serif', color='#1E293B')
    )

    return fig