# File: modules/investment_advisor.py
"""
Hệ thống Khuyến nghị Đầu tư Thông minh
Kết hợp: Tobin's Q + Financial Health Score + Risk Analysis
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ============================================================================
# PHẦN 1: PHÂN TÍCH RỦI RO - LỢI NHUẬN
# ============================================================================

def calculate_risk_return_profile(df_final, health_metrics_scored):
    """
    Tính toán Risk-Return Profile cho từng ngân hàng
    
    Return: Tobin's Q (định giá)
    Risk: Volatility của ROE + NPL
    """
    
    df = df_final.copy()
    time_col = 'year' if 'year' in df.columns else 'range'
    
    risk_return = []
    
    for bank in df['nganhang'].unique():
        bank_data = df[df['nganhang'] == bank].copy()
        
        # === RETURN (Expected Return) ===
        # Sử dụng Tobin's Q làm proxy cho potential return
        tobinq_mean = bank_data['Tobin_Q'].mean()
        tobinq_latest = bank_data.sort_values(time_col)['Tobin_Q'].iloc[-1] if len(bank_data) > 0 else np.nan
        
        # ROE trung bình
        roe_mean = bank_data['roe'].mean() * 100 if 'roe' in bank_data.columns else np.nan
        
        # === RISK (Volatility + NPL) ===
        # 1. Volatility của ROE (độ biến động)
        roe_std = bank_data['roe'].std() * 100 if 'roe' in bank_data.columns else np.nan
        
        # 2. NPL (chất lượng tài sản)
        npl_mean = bank_data['badDebtPercentage'].mean() if 'badDebtPercentage' in bank_data.columns else np.nan
        
        # 3. Leverage Risk
        lev_mean = bank_data['LEV'].mean() if 'LEV' in bank_data.columns else np.nan
        
        # Tính Risk Score (càng cao càng rủi ro)
        risk_score = 0
        if not np.isnan(roe_std):
            risk_score += roe_std * 0.4  # Volatility
        if not np.isnan(npl_mean):
            risk_score += npl_mean * 10 * 0.4  # NPL (scale up)
        if not np.isnan(lev_mean):
            risk_score += lev_mean * 20 * 0.2  # Leverage
        
        # Lấy Health Score
        health_score = health_metrics_scored[health_metrics_scored['Bank'] == bank]['Health_Score'].values[0] if bank in health_metrics_scored['Bank'].values else np.nan
        
        risk_return.append({
            'Bank': bank,
            'Tobin_Q': tobinq_latest,
            'Expected_Return': roe_mean,
            'Risk_Score': risk_score,
            'Health_Score': health_score,
            'ROE_Volatility': roe_std,
            'NPL': npl_mean
        })
    
    return pd.DataFrame(risk_return)


# ============================================================================
# PHẦN 2: PHÂN LOẠI ĐẦU TƯ (4 QUADRANTS)
# ============================================================================

def classify_investment_style(risk_return_df):
    """
    Phân loại ngân hàng theo Risk-Return Matrix
    
    4 Quadrants:
    - HIGH RETURN - LOW RISK: ⭐ BUY STRONG
    - HIGH RETURN - HIGH RISK: 🔥 AGGRESSIVE BUY
    - LOW RETURN - LOW RISK: 💼 HOLD
    - LOW RETURN - HIGH RISK: ⛔ AVOID
    """
    
    df = risk_return_df.copy()
    
    # Xác định ngưỡng (median)
    median_return = df['Expected_Return'].median()
    median_risk = df['Risk_Score'].median()
    
    def classify(row):
        ret = row['Expected_Return']
        risk = row['Risk_Score']
        health = row['Health_Score']
        
        if pd.isna(ret) or pd.isna(risk):
            # ===== BẮT ĐẦU SỬA (VIỆT HÓA) =====
            return '❓ KHÔNG CÓ DỮ LIỆU'
        
        # Kết hợp Health Score vào quyết định
        if ret >= median_return and risk <= median_risk and health >= 70:
            return '⭐ MUA MẠNH'
        elif ret >= median_return and risk <= median_risk:
            return '✅ MUA'
        elif ret >= median_return and risk > median_risk and health >= 65:
            return '🔥 MUA TĂNG TRƯỞNG'
        elif ret >= median_return and risk > median_risk:
            return '⚠️ ĐẦU CƠ'
        elif ret < median_return and risk <= median_risk and health >= 70:
            return '💼 NẮM GIỮ (AN TOÀN)'
        elif ret < median_return and risk <= median_risk:
            return '🛡️ NẮM GIỮ'
        else:
            return '⛔ TRÁNH'
            # ===== KẾT THÚC SỬA (VIỆT HÓA) =====
    
    df['Investment_Advice'] = df.apply(classify, axis=1)
    
    return df


# ============================================================================
# PHẦN 3: KHUYẾN NGHỊ CỤ THỂ
# ============================================================================

def generate_investment_recommendation(bank_name, risk_return_classified, health_metrics_scored):
    """
    Tạo khuyến nghị đầu tư chi tiết cho 1 ngân hàng
    """
    
    bank_data = risk_return_classified[risk_return_classified['Bank'] == bank_name].iloc[0]
    health_data = health_metrics_scored[health_metrics_scored['Bank'] == bank_name].iloc[0]
    
    advice = bank_data['Investment_Advice']
    tobinq = bank_data['Tobin_Q']
    health_score = bank_data['Health_Score']
    
    # === TẠO KHUYẾN NGHỊ ===
    recommendation = {
        'bank': bank_name,
        'advice': advice,
        # ===== BẮT ĐẦU SỬA (VIỆT HÓA) =====
        'confidence': 'CAO' if health_score >= 75 else 'TRUNG BÌNH' if health_score >= 65 else 'THẤP',
        # ===== KẾT THÚC SỬA (VIỆT HÓA) =====
        'reasons': []
    }
    
    # Lý do cụ thể
    # ===== BẮT ĐẦU SỬA (VIỆT HÓA LOGIC IF) =====
    if '⭐ MUA MẠNH' in advice or '✅ MUA' in advice:
        recommendation['reasons'].append(f"✅ Định giá hấp dẫn (Tobin's Q: {tobinq:.3f})")
        recommendation['reasons'].append(f"✅ Sức khỏe tài chính tốt ({health_score:.1f}/100)")
        recommendation['reasons'].append(f"✅ Rủi ro thấp, lợi nhuận ổn định")
        recommendation['action'] = 'MUA VÀO'
        recommendation['color'] = '#10B981'
        
    elif '🔥 MUA TĂNG TRƯỞNG' in advice or '⚠️ ĐẦU CƠ' in advice:
        recommendation['reasons'].append(f"⚠️ Tiềm năng lợi nhuận cao nhưng rủi ro tăng")
        recommendation['reasons'].append(f"💡 Phù hợp nhà đầu tư chấp nhận rủi ro")
        recommendation['reasons'].append(f"📊 Tobin's Q: {tobinq:.3f}")
        recommendation['action'] = 'MUA (RỦI RO CAO)'
        recommendation['color'] = '#F59E0B'
        
    elif '💼 NẮM GIỮ (AN TOÀN)' in advice or '🛡️ NẮM GIỮ' in advice:
        recommendation['reasons'].append(f"📊 Ổn định nhưng tiềm năng tăng trưởng thấp")
        recommendation['reasons'].append(f"🛡️ An toàn cho danh mục dài hạn")
        recommendation['reasons'].append(f"💼 Health Score: {health_score:.1f}/100")
        recommendation['action'] = 'NẮM GIỮ'
        recommendation['color'] = '#3B82F6'
        
    else:  # TRÁNH
        recommendation['reasons'].append(f"❌ Rủi ro cao, lợi nhuận thấp")
        recommendation['reasons'].append(f"⚠️ Chất lượng tài sản kém")
        recommendation['reasons'].append(f"📉 Health Score thấp: {health_score:.1f}/100")
        recommendation['action'] = 'TRÁNH'
        recommendation['color'] = '#EF4444'
    
    # ===== KẾT THÚC SỬA (VIỆT HÓA LOGIC IF) =====

    # Thêm thông tin chi tiết
    recommendation['details'] = {
        'Tobin_Q': tobinq,
        'Health_Score': health_score,
        'ROE': bank_data['Expected_Return'],
        'Risk': bank_data['Risk_Score'],
        'CAR': health_data.get('CAR', np.nan),
        'NPL': health_data.get('NPL', np.nan),
        'ROA': health_data.get('ROA', np.nan)
    }
    
    return recommendation


# ============================================================================
# PHẦN 4: PORTFOLIO SUGGESTIONS (Danh mục đề xuất)
# ============================================================================

def suggest_portfolio(risk_return_classified, risk_appetite='BALANCED'):
    """
    Đề xuất danh mục đầu tư dựa trên khẩu vị rủi ro
    
    risk_appetite:
    - CONSERVATIVE: Ưu tiên an toàn, chấp nhận lợi nhuận thấp
    - BALANCED: Cân bằng risk-return
    - AGGRESSIVE: Ưu tiên lợi nhuận, chấp nhận rủi ro cao
    """
    
    df = risk_return_classified.copy()
    
    portfolio = {
        'strategy': risk_appetite,
        'banks': [],
        'rationale': ''
    }
    
    if risk_appetite == 'CONSERVATIVE':
        # Chọn các ngân hàng: BUY STRONG, BUY, HOLD (SAFE)
        # ===== BẮT ĐẦU SỬA (VIỆT HÓA) =====
        selected = df[df['Investment_Advice'].isin(['⭐ MUA MẠNH', '✅ MUA', '💼 NẮM GIỮ (AN TOÀN)'])].copy()
        # ===== KẾT THÚC SỬA (VIỆT HÓA) =====
        selected = selected.sort_values('Health_Score', ascending=False).head(5)
        portfolio['rationale'] = 'Danh mục an toàn, tập trung vào sức khỏe tài chính và ổn định'
        
    elif risk_appetite == 'BALANCED':
        # Chọn mix: 60% an toàn + 40% tăng trưởng
        # ===== BẮT ĐẦU SỬA (VIỆT HÓA) =====
        safe_banks = df[df['Investment_Advice'].isin(['⭐ MUA MẠNH', '✅ MUA'])].sort_values('Health_Score', ascending=False).head(3)
        growth_banks = df[df['Investment_Advice'].isin(['🔥 MUA TĂNG TRƯỞNG'])].sort_values('Expected_Return', ascending=False).head(2)
        # ===== KẾT THÚC SỬA (VIỆT HÓA) =====
        selected = pd.concat([safe_banks, growth_banks])
        portfolio['rationale'] = 'Danh mục cân bằng: 60% an toàn, 40% tăng trưởng'
        
    else:  # AGGRESSIVE
        # Chọn các ngân hàng: BUY STRONG, AGGRESSIVE BUY, SPECULATIVE
        # ===== BẮT ĐẦU SỬA (VIỆT HÓA) =====
        selected = df[df['Investment_Advice'].isin(['⭐ MUA MẠNH', '🔥 MUA TĂNG TRƯỞNG', '⚠️ ĐẦU CƠ'])].copy()
        # ===== KẾT THÚC SỬA (VIỆT HÓA) =====
        selected = selected.sort_values('Expected_Return', ascending=False).head(5)
        portfolio['rationale'] = 'Danh mục tăng trưởng cao, chấp nhận rủi ro'
    
    # Lưu danh sách ngân hàng
    for _, row in selected.iterrows():
        portfolio['banks'].append({
            'name': row['Bank'],
            'advice': row['Investment_Advice'],
            'expected_return': row['Expected_Return'],
            'risk': row['Risk_Score'],
            'health': row['Health_Score']
        })
    
    return portfolio


# ============================================================================
# PHẦN 5: BIỂU ĐỒ TRỰC QUAN
# ============================================================================

import plotly.graph_objects as go
import pandas as pd
import numpy as np


def create_risk_return_scatter(risk_return_classified):
    """
    Tạo biểu đồ Risk-Return Scatter với 4 quadrants
    Style: Giữ nguyên logic cũ (markers+text, nền xám) và tối ưu hóa độ sắc nét
    """

    df = risk_return_classified.copy()

    # Màu sắc theo khuyến nghị (GIỮ NGUYÊN)
    color_map = {
        '⭐ MUA MẠNH': '#10B981',
        '✅ MUA': '#3B82F6',
        '🔥 MUA TĂNG TRƯỞNG': '#F59E0B',
        '⚠️ ĐẦU CƠ': '#FB923C',
        '💼 NẮM GIỮ (AN TOÀN)': '#6B7280',
        '🛡️ NẮM GIỮ': '#9CA3AF',
        '⛔ TRÁNH': '#EF4444',
        '❓ KHÔNG CÓ DỮ LIỆU': '#D1D5DB'
    }

    df['Color'] = df['Investment_Advice'].map(color_map)

    # Tính toán Trung vị
    median_return = df['Expected_Return'].median()
    median_risk = df['Risk_Score'].median()

    fig = go.Figure()

    # ===== XỬ LÝ OUTLIER (GIỮ NGUYÊN LOGIC CŨ) =====
    if 'Risk_Score' in df.columns:
        risk_q98 = df['Risk_Score'].quantile(0.98)
        df_normal = df[df['Risk_Score'] < risk_q98]
        df_outlier = df[df['Risk_Score'] >= risk_q98]
    else:
        df_normal = df
        df_outlier = pd.DataFrame()

    # Gộp dữ liệu để vẽ
    all_data = [
        (df_normal, False),
        (df_outlier, True)
    ]

    # --- VẼ CÁC ĐIỂM DỮ LIỆU (MARKERS+TEXT) ---
    for df_subset, is_outlier in all_data:
        for advice in df_subset['Investment_Advice'].unique():
            data = df_subset[df_subset['Investment_Advice'] == advice]

            trace_name = f'<b>{advice}</b>'
            if is_outlier:
                trace_name = f"<b>{advice}</b> (Outlier)"

            fig.add_trace(go.Scatter(
                x=data['Risk_Score'],
                y=data['Expected_Return'],
                # GIỮ NGUYÊN: mode='markers+text' (Hiển thị tên trên chart)
                mode='markers+text',
                name=trace_name,
                visible='legendonly' if is_outlier else True,
                marker=dict(
                    size=data['Health_Score'] / 2.2,  # Tăng kích thước bong bóng nhẹ
                    color=data['Color'],
                    line=dict(color='white', width=1.5),  # Viền trắng tinh tế hơn
                    opacity=0.9
                ),
                text=data['Bank'],
                textposition='top center',
                # Tăng độ tương phản cho text
                textfont=dict(size=10, color='#1E293B', family='Inter', weight='bold'),
                hovertemplate='<b>%{text}</b><br>ROE: %{y:.2f}%<br>Risk: %{x:.2f}<extra></extra>'
            ))

    # --- THÊM ĐƯỜNG TRUNG VỊ ---
    # Sử dụng màu tối hơn cho đường dash để nổi bật trên nền xám
    fig.add_hline(y=median_return, line_dash="dash", line_color="#475569", line_width=1.5,
                  annotation_text=" Median ROE")
    fig.add_vline(x=median_risk, line_dash="dash", line_color="#475569", line_width=1.5,
                  annotation_text=" Median Risk ")

    # --- ANNOTATIONS CHO 4 QUADRANTS (GIỮ NGUYÊN LOGIC BẠN ĐÃ VIỆT HÓA) ---
    # Dùng màu nền mờ để text nổi bật trên nền xám

    # TỐT NHẤT
    fig.add_annotation(x=median_risk * 0.5, y=median_return * 1.3, text="⭐ TỐT NHẤT<br>ĐỂ MUA", showarrow=False,
                       font=dict(size=14, color='#10B981', weight='bold'),
                       bgcolor="rgba(255,255,255,0.7)", borderpad=4)
    # TĂNG TRƯỞNG
    fig.add_annotation(x=median_risk * 1.5, y=median_return * 1.3, text="🔥 TĂNG TRƯỞNG<br>CAO", showarrow=False,
                       font=dict(size=14, color='#F59E0B', weight='bold'),
                       bgcolor="rgba(255,255,255,0.7)", borderpad=4)
    # AN TOÀN
    fig.add_annotation(x=median_risk * 0.5, y=median_return * 0.7, text="💼 AN TOÀN<br>NẮM GIỮ", showarrow=False,
                       font=dict(size=14, color='#3B82F6', weight='bold'),
                       bgcolor="rgba(255,255,255,0.7)", borderpad=4)
    # TRÁNH
    fig.add_annotation(x=median_risk * 1.5, y=median_return * 0.7, text="⛔ TRÁNH", showarrow=False,
                       font=dict(size=14, color='#EF4444', weight='bold'),
                       bgcolor="rgba(255,255,255,0.7)", borderpad=4)

    # --- LAYOUT CUỐI CÙNG (GIỮ NGUYÊN NỀN, TĂNG TƯƠNG PHẢN CHỮ) ---
    fig.update_layout(
        title={
            'text': '<b>☝️ Phân tích Rủi ro - Lợi nhuận & Ma trận Đầu tư</b>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'color': '#1E293B', 'family': 'Inter'}
        },
        xaxis=dict(
            title=dict(
                text='<b>Risk Score (Rủi ro) →</b>',
                font=dict(size=13, color='#1E293B', family='Inter')
            ),
            tickfont=dict(size=11, color='#1E293B'),
            showgrid=False,
            zeroline=False
        ),
        yaxis=dict(
            title=dict(
                text='<b>Expected Return (ROE %) →</b>',
                font=dict(size=13, color='#1E293B', family='Inter')
            ),
            tickfont=dict(size=11, color='#1E293B'),
            showgrid=False,
            zeroline=False
        ),
        height=650,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#F8F9FA',  # Giữ nền xám nhạt
        legend=dict(
            orientation='v',
            yanchor='top',
            y=0.99,
            xanchor='right',
            x=0.99,  # Đặt ở góc phải trong chart
            bgcolor='rgba(255,255,255,0.95)',
            bordercolor='#CBD5E1',
            borderwidth=1,
            title='Lời khuyên',
            font=dict(color='#334155')
        ),
        margin=dict(l=40, r=40, t=80, b=40),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Inter", bordercolor='#334155')
    )

    return fig