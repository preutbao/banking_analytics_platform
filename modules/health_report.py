# File: modules/health_report.py
"""
Module Báo cáo Sức khỏe Tài chính Chi tiết
Bao gồm: Hiệu quả sinh lời, Chất lượng tài sản, Thanh khoản, An toàn vốn, Tăng trưởng
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ============================================================================
# PHẦN 1: TÍNH TOÁN CHỈ SỐ CHI TIẾT (SỬA LẠI PHỤ HỢP DỮ LIỆU)
# ============================================================================

def calculate_detailed_metrics(df_final):
    """
    Tính toán tất cả các chỉ số chi tiết cho báo cáo
    Dựa trên các cột có sẵn trong df_final
    """
    time_col = 'year' if 'year' in df_final.columns else 'range'
    
    # Lấy dữ liệu mới nhất
    latest_data = df_final.sort_values(time_col).groupby('nganhang').tail(1).copy()
    
    metrics = pd.DataFrame()
    metrics['Bank'] = latest_data['nganhang'].values
    metrics['Period'] = latest_data[time_col].values
    
    # === HIỆU QUẢ SINH LỜI ===
    # Thu nhập lãi thuần (Net Interest Margin)
    metrics['Net_Interest_Income'] = latest_data['interestMargin'].values * 100
    
    # Lợi nhuận ròng - Tính từ ROE và Equity (ước tính)
    # Hoặc dùng postTaxOnToi nếu có
    metrics['Net_Profit_Margin'] = latest_data['postTaxOnToi'].values * 100
    
    metrics['ROE'] = latest_data['roe'].values * 100
    metrics['ROA'] = latest_data['roa'].values * 100
    metrics['NIM'] = latest_data['interestMargin'].values * 100
    
    # Thu nhập ngoài lãi
    metrics['Non_Interest_Income'] = latest_data['nonInterestOnToi'].values * 100
    
    # === CHẤT LƯỢNG TÀI SẢN ===
    metrics['NPL_Ratio'] = latest_data['badDebtPercentage'].values
    
    # Tỷ lệ bao phủ nợ xấu (Provision on Bad Debt)
    metrics['NPL_Coverage'] = latest_data['provisionOnBadDebt'].values * 100
    
    # Nợ xấu trên tổng tài sản
    metrics['NPL_on_Assets'] = latest_data['badDebtOnAsset'].values * 100
    
    # === THANH KHOẢN ===
    # LDR - Loan to Deposit Ratio
    metrics['LDR'] = latest_data['loanOnDeposit'].values * 100
    
    # CASA - Dùng liquidityOnLiability làm proxy
    metrics['CASA_Ratio'] = latest_data['liquidityOnLiability'].values * 100
    
    # Tỷ lệ cho vay trên tài sản
    metrics['Loan_to_Asset'] = latest_data['loanOnAsset'].values * 100
    
    # Tỷ lệ cho vay trên tài sản sinh lời
    metrics['Loan_to_Earning_Asset'] = latest_data['loanOnEarnAsset'].values * 100
    
    # === AN TOÀN VỐN ===
    # CAR - Equity on Total Asset
    metrics['CAR'] = latest_data['equityOnTotalAsset'].values * 100
    
    # Equity on Liability
    metrics['Equity_on_Liability'] = latest_data['equityOnLiability'].values * 100
    
    # Đòn bẩy tài chính
    metrics['LEV'] = latest_data['LEV'].values if 'LEV' in latest_data.columns else np.nan
    
    # Equity on Loan
    metrics['Equity_on_Loan'] = latest_data['equityOnLoan'].values * 100
    
    # === ĐỊNH GIÁ ===
    metrics['P/B'] = latest_data['priceToBook'].values
    metrics['P/E'] = latest_data['priceToEarning'].values
    
    # EPS và Book Value per Share
    metrics['EPS'] = latest_data['earningPerShare'].values
    metrics['BVPS'] = latest_data['bookValuePerShare'].values
    
    # === CHI PHÍ VÀ HIỆU QUẢ ===
    metrics['CIR'] = latest_data['costToIncome'].values * 100
    metrics['Cost_of_Financing'] = latest_data['costOfFinancing'].values * 100
    
    # Pre-provision profit
    metrics['Pre_Provision_Margin'] = latest_data['preProvisionOnToi'].values * 100
    
    # === QUY MÔ & TĂNG TRƯỞNG ===
    metrics['SIZE'] = latest_data['SIZE'].values if 'SIZE' in latest_data.columns else np.nan
    metrics['Credit_Growth'] = latest_data['creditGrowth'].values * 100 if 'creditGrowth' in latest_data.columns else np.nan
    metrics['GROWTH'] = latest_data['GROWTH'].values if 'GROWTH' in latest_data.columns else np.nan
    
    # === NỢ XẤU ===
    metrics['Cancel_Debt'] = latest_data['cancelDebt'].values * 100 if 'cancelDebt' in latest_data.columns else np.nan
    
    return metrics


def calculate_growth_metrics(df_final):
    """
    Tính toán các chỉ số tăng trưởng (YoY hoặc QoQ)
    """
    time_col = 'year' if 'year' in df_final.columns else 'range'
    #time_col = 'range' if 'range' in df_final.columns else 'year'
    df = df_final.sort_values([time_col, 'nganhang']).copy()
    
    growth_metrics = []
    
    for bank in df['nganhang'].unique():
        bank_data = df[df['nganhang'] == bank].sort_values(time_col).copy()
        
        if len(bank_data) < 2:
            continue
        
        # Lấy 2 kỳ gần nhất
        current = bank_data.iloc[-1]
        previous = bank_data.iloc[-2]
        
        def calc_growth(curr_val, prev_val):
            if pd.notna(curr_val) and pd.notna(prev_val) and prev_val != 0:
                return ((curr_val - prev_val) / abs(prev_val)) * 100
            return np.nan
        
        growth_metrics.append({
            'Bank': bank,
            'ROE_Change': calc_growth(current.get('roe', np.nan), previous.get('roe', np.nan)),
            'ROA_Change': calc_growth(current.get('roa', np.nan), previous.get('roa', np.nan)),
            'NIM_Growth': calc_growth(current.get('interestMargin', np.nan), previous.get('interestMargin', np.nan)),
            'Credit_Growth': current.get('creditGrowth', 0) * 100 if 'creditGrowth' in current.index else np.nan,
            'NPL_Change': calc_growth(current.get('badDebtPercentage', np.nan), previous.get('badDebtPercentage', np.nan)),
            'EPS_Change': calc_growth(current.get('earningPerShare', np.nan), previous.get('earningPerShare', np.nan)),
            'BVPS_Change': calc_growth(current.get('bookValuePerShare', np.nan), previous.get('bookValuePerShare', np.nan)),
            'CIR_Change': calc_growth(current.get('costToIncome', np.nan), previous.get('costToIncome', np.nan))
        })
    
    return pd.DataFrame(growth_metrics)


def calculate_health_trend(df_final, health_scored):
    """
    Tính xu hướng sức khỏe tài chính theo thời gian
    """
    #time_col = 'year' if 'year' in df_final.columns else 'range'
    time_col = 'range' if 'range' in df_final.columns else 'year'
    trend_data = []
    
    for bank in df_final['nganhang'].unique():
        bank_df = df_final[df_final['nganhang'] == bank].sort_values(time_col).copy()
        
        for _, row in bank_df.iterrows():
            # Tính health score đơn giản cho mỗi thời điểm
            roe = row.get('roe', 0) * 100
            roa = row.get('roa', 0) * 100
            npl = row.get('badDebtPercentage', 3)
            car = row.get('equityOnTotalAsset', 0) * 100
            cir = row.get('costToIncome', 50) * 100
            
            # Score đơn giản (0-100)
            roe_score = min(roe / 20 * 100, 100) if roe > 0 else 0
            roa_score = min(roa / 2 * 100, 100) if roa > 0 else 0
            npl_score = max(0, 100 - npl / 3 * 100)
            car_score = min(car / 12 * 100, 100) if car > 0 else 0
            cir_score = max(0, 100 - cir / 50 * 100)
            
            score = (roe_score * 0.25 + 
                    roa_score * 0.2 + 
                    npl_score * 0.25 + 
                    car_score * 0.2 + 
                    cir_score * 0.1)
            
            trend_data.append({
                'Bank': bank,
                'Period': row[time_col],
                'Health_Score': score,
                'ROE': roe,
                'ROA': roa,
                'NPL': npl,
                'CAR': car,
                'CIR': cir
            })
    
    return pd.DataFrame(trend_data)


# ============================================================================
# PHẦN 2: BIỂU ĐỒ TAB 1 - TỔNG QUAN
# ============================================================================

def create_overview_kpi_cards(metrics_df, selected_bank):
    """
    Tạo các KPI cards cho tổng quan
    """
    bank_metrics = metrics_df[metrics_df['Bank'] == selected_bank].iloc[0]
    
    kpis = {
        'Thu nhập lãi (NIM)': f"{bank_metrics.get('Net_Interest_Income', 0):.2f}%",
        'Lợi nhuận/TOI': f"{bank_metrics.get('Net_Profit_Margin', 0):.2f}%",
        'Tỷ lệ nợ xấu (NPL)': f"{bank_metrics.get('NPL_Ratio', 0):.2f}%",
        'Bao phủ nợ xấu': f"{bank_metrics.get('NPL_Coverage', 0):.1f}%",
        'Thanh khoản': f"{bank_metrics.get('CASA_Ratio', 0):.1f}%",
        'ROE': f"{bank_metrics.get('ROE', 0):.2f}%",
        'CAR': f"{bank_metrics.get('CAR', 0):.2f}%",
        'P/B': f"{bank_metrics.get('P/B', 0):.2f}x"
    }
    
    return kpis


# File: modules/health_report.py
import plotly.graph_objects as go
from plotly.subplots import make_subplots


# Đảm bảo bạn đã import thư viện

def create_profitability_chart(df_all_data, selected_bank, duration):
    """
    Biểu đồ xu hướng hiệu quả sinh lời (ROE & ROA) theo thời gian - Phong cách Ngân hàng Tinh tế
    """
    time_col = 'year' if duration == 'yearly' else 'range'
    bank_data = df_all_data[df_all_data['nganhang'] == selected_bank].sort_values(time_col)

    # Định nghĩa màu sắc cao cấp: Xanh Navy/Xanh Dương Mềm mại và Xanh Ngọc Tinh tế
    ROE_COLOR = '#1E40AF'  # Xanh Navy Đậm
    ROA_COLOR = '#059669'  # Xanh Ngọc Thẫm
    AXIS_COLOR = '#6B7280'  # Xám trung tính cho trục và font
    TITLE_COLOR = '#1F2937'
    FONT_FAMILY = 'Arial, sans-serif'

    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Tỷ suất Sinh lời trên Vốn Chủ sở hữu (ROE - %)',
                        'Tỷ suất Sinh lời trên Tài sản (ROA - %)'),
        shared_xaxes=True,
        vertical_spacing=0.18  # Tăng khoảng cách để thoáng hơn
    )

    # Biểu đồ ROE
    fig.add_trace(
        go.Scatter(
            x=bank_data[time_col],
            y=bank_data['roe'] * 100,
            name='ROE',
            mode='lines+markers',
            line=dict(color=ROE_COLOR, width=3, dash='solid'),  # Đường nét mảnh
            marker=dict(size=9, color='white', symbol='circle',
                        line=dict(width=2, color=ROE_COLOR)),  # Marker rỗng viền màu
            hovertemplate="<b style='color:" + ROE_COLOR + "'>ROE:</b> %{y:.2f}%<extra></extra>"
        ),
        row=1, col=1
    )

    # Biểu đồ ROA
    fig.add_trace(
        go.Scatter(
            x=bank_data[time_col],
            y=bank_data['roa'] * 100,
            name='ROA',
            mode='lines+markers',
            line=dict(color=ROA_COLOR, width=3, dash='solid'),
            marker=dict(size=9, color='white', symbol='circle',
                        line=dict(width=2, color=ROA_COLOR)),  # Marker rỗng viền màu
            hovertemplate="<b style='color:" + ROA_COLOR + "'>ROA:</b> %{y:.2f}%<extra></extra>"
        ),
        row=2, col=1
    )

    # Cập nhật Layout chung
    fig.update_layout(
        height=580,
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#FFFFFF',  # Nền trắng sạch
        hovermode='x unified',
        margin=dict(t=50, b=40, l=40, r=40)
    )

    # Cải thiện Trục (Trắng Sạch)
    fig.update_yaxes(
        tickfont=dict(color=AXIS_COLOR, size=10, family=FONT_FAMILY),
        gridcolor='#F3F4F6',  # Lưới siêu nhạt
        zeroline=True,
        zerolinecolor=AXIS_COLOR,
        zerolinewidth=0.5,
        title_font=dict(color=AXIS_COLOR, size=12),
    )

    fig.update_xaxes(
        tickfont=dict(color=AXIS_COLOR, size=10, family=FONT_FAMILY),
        linecolor='#E5E7EB',  # Đường trục rất mỏng
        title_font=dict(color=AXIS_COLOR, size=12),
        showgrid=False  # Ẩn lưới dọc
    )

    # Chỉ hiển thị năm/range có dữ liệu
    if duration == 'yearly':
        years_with_data = sorted(bank_data[time_col].astype(int).unique())
        fig.update_xaxes(
            tickmode='array',
            tickvals=years_with_data,
            ticktext=[str(y) for y in years_with_data],
            row=2, col=1
        )

    # Tiêu đề phụ của subplot
    fig.for_each_annotation(lambda a: a.update(font=dict(size=13, color=TITLE_COLOR)))

    return fig


# File: modules/health_report.py
import plotly.graph_objects as go
from plotly.subplots import make_subplots


# Đảm bảo bạn đã import thư viện

def create_asset_quality_chart(df_all_data, selected_bank, duration):
    """
    Biểu đồ xu hướng chất lượng tài sản (NPL & Coverage) theo thời gian - Phiên bản đẹp
    """
    time_col = 'year' if duration == 'yearly' else 'range'
    bank_data = df_all_data[df_all_data['nganhang'] == selected_bank].sort_values(time_col)

    # Định nghĩa màu sắc cao cấp
    NPL_COLOR = '#EF4444'  # Đỏ mạnh (Rủi ro)
    COVERAGE_COLOR = '#047857'  # Xanh lá đậm (Bảo đảm/Sức khỏe)
    TITLE_COLOR = '#1F2937'
    AXIS_COLOR = '#6B7280'
    FONT_FAMILY = 'Arial, sans-serif'

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Trace 1: NPL Ratio (Line) - Trục Y chính (Trái)
    fig.add_trace(go.Scatter(
        x=bank_data[time_col],
        y=bank_data['badDebtPercentage'],
        mode='lines+markers',
        name='Tỷ lệ nợ xấu (NPL %)',
        marker=dict(size=9, color='white', symbol='circle', line=dict(width=2, color=NPL_COLOR)),
        # Marker rỗng viền màu Đỏ
        line=dict(color=NPL_COLOR, width=3, dash='dash'),
        hovertemplate="<b style='color:" + NPL_COLOR + "'>NPL:</b> %{y:.2f}%<extra></extra>"
    ), secondary_y=False)

    # Trace 2: NPL Coverage (Bar) - Trục Y thứ cấp (Phải)
    fig.add_trace(go.Bar(
        x=bank_data[time_col],
        y=bank_data['provisionOnBadDebt'] * 100,
        name='Tỷ lệ Bao phủ nợ xấu (%)',
        marker=dict(color=COVERAGE_COLOR, opacity=0.8, line=dict(width=0)),  # Bar đậm màu, không viền
        hovertemplate="<b style='color:" + COVERAGE_COLOR + "'>Bao phủ:</b> %{y:.0f}%<extra></extra>"
    ), secondary_y=True)

    # Cập nhật Layout chung
    fig.update_layout(
        height=500,
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1,
                    font=dict(color=AXIS_COLOR, size=11)),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#FFFFFF',  # Nền trắng sạch
        hovermode='x unified',
        margin=dict(t=50, b=40, l=40, r=40)
    )

    # Cải thiện Trục Y chính (Trái - NPL)
    fig.update_yaxes(
        side='left',
        tickfont=dict(color=NPL_COLOR, size=10),
        gridcolor='#F3F4F6',  # Lưới siêu nhạt
        showgrid=True,
        secondary_y=False  # Đảm bảo áp dụng cho trục chính
    )

    # Cải thiện Trục Y thứ cấp (Phải - Coverage)
    fig.update_yaxes(
        side='right',
        tickfont=dict(color=COVERAGE_COLOR, size=10),
        gridcolor='#F3F4F6',
        showgrid=False,  # Ẩn lưới cho trục phải để tránh rối mắt
        secondary_y=True
    )

    # Cải thiện Trục X
    fig.update_xaxes(
        tickfont=dict(color=AXIS_COLOR, size=10, family=FONT_FAMILY),
        linecolor='#E5E7EB',
        showgrid=False
    )

    # Chỉ hiển thị năm có dữ liệu
    if duration == 'yearly':
        years_with_data = sorted(bank_data[time_col].astype(int).unique())
        fig.update_xaxes(
            tickmode='array',
            tickvals=years_with_data,
            ticktext=[str(y) for y in years_with_data]
        )

    return fig


# File: modules/health_report.py
import plotly.graph_objects as go
from plotly.subplots import make_subplots


# Đảm bảo bạn đã import thư viện

def create_growth_chart(df_all_data, selected_bank, duration):
    """
    Biểu đồ xu hướng tăng trưởng (Tín dụng & EPS) theo thời gian - Phiên bản Tối ưu
    """
    time_col = 'year' if duration == 'yearly' else 'range'
    bank_data = df_all_data[df_all_data['nganhang'] == selected_bank].sort_values(time_col)

    # Định nghĩa màu sắc cao cấp
    CREDIT_COLOR = '#1E40AF'  # Xanh Navy Đậm (Tín dụng)
    EPS_COLOR = '#F59E0B'  # Vàng Cam (Lợi nhuận/Động lực)
    TITLE_COLOR = '#1F2937'
    AXIS_COLOR = '#6B7280'
    FONT_FAMILY = 'Arial, sans-serif'

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Trace 1: Credit Growth (Bar) - Trục Y chính (Trái)
    fig.add_trace(go.Bar(
        x=bank_data[time_col],
        y=bank_data['creditGrowth'] * 100,
        name='Tăng trưởng Tín dụng (%)',
        marker=dict(color=CREDIT_COLOR, opacity=0.8, line=dict(width=0)),
        hovertemplate="<b style='color:" + CREDIT_COLOR + "'>Tín dụng:</b> %{y:.2f}%<extra></extra>"
    ), secondary_y=False)

    # Trace 2: EPS Change (Line) - Trục Y thứ cấp (Phải)
    fig.add_trace(go.Scatter(
        x=bank_data[time_col],
        y=bank_data['epsChange'] * 100,
        mode='lines+markers',
        name='Tăng trưởng EPS (%)',
        line=dict(color=EPS_COLOR, width=3, dash='solid'),
        marker=dict(size=9, color='white', symbol='diamond',
                    line=dict(width=2, color=EPS_COLOR)),  # Marker rỗng hình kim cương
        hovertemplate="<b style='color:" + EPS_COLOR + "'>EPS:</b> %{y:.2f}%<extra></extra>"
    ), secondary_y=True)

    # Cập nhật Layout chung
    fig.update_layout(
        height=500,
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1,
                    font=dict(color=AXIS_COLOR, size=11)),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#FFFFFF',  # Nền trắng sạch
        hovermode='x unified',
        barmode='group',  # Đảm bảo Bar không bị chồng
        margin=dict(t=50, b=40, l=40, r=40)
    )

    # Cải thiện Trục Y chính (Trái - Tín dụng)
    fig.update_yaxes(
        title=dict(text='Tăng trưởng Tín dụng (%)', font=dict(color=CREDIT_COLOR, size=12, family=FONT_FAMILY)),
        side='left',
        tickfont=dict(color=CREDIT_COLOR, size=10),
        gridcolor='#F3F4F6',  # Lưới siêu nhạt
        showgrid=True,
        secondary_y=False
    )

    # Cải thiện Trục Y thứ cấp (Phải - EPS)
    fig.update_yaxes(
        title=dict(text='Tăng trưởng EPS (%)', font=dict(color=EPS_COLOR, size=12, family=FONT_FAMILY)),
        side='right',
        tickfont=dict(color=EPS_COLOR, size=10),
        gridcolor='#F3F4F6',
        showgrid=False,  # Ẩn lưới cho trục phải
        secondary_y=True
    )

    # Cải thiện Trục X
    fig.update_xaxes(
        tickfont=dict(color=AXIS_COLOR, size=10, family=FONT_FAMILY),
        linecolor='#E5E7EB',
        showgrid=False
    )

    # Chỉ hiển thị năm có dữ liệu
    if duration == 'yearly':
        years_with_data = sorted(bank_data[time_col].astype(int).unique())
        fig.update_xaxes(
            tickmode='array',
            tickvals=years_with_data,
            ticktext=[str(y) for y in years_with_data]
        )

    return fig

# File: modules/health_report.py

# Mở file: modules/health_report.py
# Xóa hàm create_ldr_chart cũ (dòng 510) và thay bằng hàm này:
import plotly.graph_objects as go


# Đảm bảo bạn đã import thư viện
import plotly.graph_objects as go


# Đảm bảo bạn đã import thư viện

def create_ldr_chart(df_all_data, selected_bank, duration):
    """
    Biểu đồ xu hướng LDR (Loan to Deposit Ratio) theo thời gian - Phiên bản Tinh tế (Không Tên Biểu Đồ)
    """
    time_col = 'year' if duration == 'yearly' else 'range'
    bank_data = df_all_data[df_all_data['nganhang'] == selected_bank].sort_values(time_col)

    # Định nghĩa màu sắc cao cấp
    LDR_COLOR = '#6D28D9'  # Tím Hoàng Gia (Royal Purple)
    SAFE_ZONE_COLOR = '#059669'  # Xanh Lá Đậm Tinh tế
    TITLE_COLOR = '#1F2937'
    AXIS_COLOR = '#6B7280'
    FONT_FAMILY = 'Arial, sans-serif'

    fig = go.Figure()

    # Trace 1: Đường xu hướng LDR
    fig.add_trace(go.Scatter(
        x=bank_data[time_col],
        y=bank_data['loanOnDeposit'] * 100,
        mode='lines+markers',
        name='LDR (%)',
        line=dict(color=LDR_COLOR, width=3.5, dash='solid'),
        marker=dict(size=9, color='white', symbol='circle',
                    line=dict(width=2, color=LDR_COLOR)),
        fill='tozeroy',
        fillcolor='rgba(109, 40, 217, 0.08)',
        hovertemplate="<b style='color:" + LDR_COLOR + "'>LDR:</b> %{y:.2f}%<extra></extra>"
    ))

    # Thêm vùng an toàn
    fig.add_hrect(
        y0=70, y1=85,
        fillcolor=SAFE_ZONE_COLOR,
        opacity=0.1,
        layer='below',
        line=dict(width=0)
    )

    # Thêm chú thích cho vùng an toàn
    fig.add_annotation(
        x=bank_data[time_col].iloc[0],
        y=85,
        text="Vùng An Toàn (70% - 85%)",
        showarrow=False,
        font=dict(size=11, color=SAFE_ZONE_COLOR, family=FONT_FAMILY),
        yref="y",
        xanchor="left",
        bgcolor="rgba(255, 255, 255, 0.7)",
        borderpad=4
    )

    # Cập nhật Layout chung
    fig.update_layout(
        # ĐÃ XÓA TÊN BIỂU ĐỒ (title=f'<b>...</b>')
        height=500,
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#FFFFFF',
        hovermode='x unified',
        margin=dict(t=30, b=40, l=40, r=40)  # Giảm margin trên vì không còn tiêu đề
    )

    # Cải thiện Trục Y (Đã bỏ title_text trong hàm gốc nên cần khôi phục lại title)
    fig.update_yaxes(
        title=dict(text='LDR (%)', font=dict(color=AXIS_COLOR, size=12, family=FONT_FAMILY)),
        # Khôi phục tiêu đề trục Y
        tickfont=dict(color=AXIS_COLOR, size=10),
        gridcolor='#F3F4F6',
        zeroline=False,
        rangemode='tozero'
    )

    # Cải thiện Trục X
    fig.update_xaxes(
        tickfont=dict(color=AXIS_COLOR, size=10, family=FONT_FAMILY),
        linecolor='#E5E7EB',
        showgrid=False
    )

    # Chỉ hiển thị năm có dữ liệu
    if duration == 'yearly':
        years_with_data = sorted(bank_data[time_col].astype(int).unique())
        fig.update_xaxes(
            tickmode='array',
            tickvals=years_with_data,
            ticktext=[str(y) for y in years_with_data]
        )

    return fig

# ============================================================================
# PHẦN 3: BIỂU ĐỒ TAB 2 - CÂN ĐỐI KẾ TOÁN
# ============================================================================
def create_balance_sheet_chart(metrics_df):
    """
    Biểu đồ so sánh cân đối kế toán (dùng tỷ lệ %) - Phiên bản Tươi Tắn, Hiện Đại
    """
    # 1. Định nghĩa màu sắc TƯƠI TẮN và font
    LOAN_ASSET_COLOR = '#6A5ACD'  # Tím Đậm (Slate Blue)
    CAR_COLOR = '#A3D900'  # Xanh Lá Chuối Sáng
    EQUITY_LOAN_COLOR = '#FFD700'  # Vàng Nắng (Gold)
    TITLE_COLOR = '#1A1A1A'
    AXIS_COLOR = '#5A6270'
    FONT_FAMILY = 'Arial, sans-serif'

    # 2. Chuẩn bị dữ liệu: Sắp xếp theo CAR và lấy Top 10
    # Đảm bảo cột 'Bank' và các cột tỷ lệ tồn tại trong metrics_df
    df = metrics_df.sort_values('CAR', ascending=False).head(10).copy()

    fig = go.Figure()

    # Trace 1: Cho vay / Tài sản (Loan_to_Asset)
    fig.add_trace(go.Bar(
        x=df['Bank'],
        y=df['Loan_to_Asset'],
        name='Cho vay / Tài sản (%)',
        marker=dict(color=LOAN_ASSET_COLOR, opacity=0.9),
        text=df['Loan_to_Asset'],
        textposition='outside',  # Đặt text bên ngoài cột
        texttemplate='%{text:.1f}%',
        hovertemplate="<b>%{x}</b><br>Cho vay/Tài sản: %{y:.1f}%<extra></extra>"
    ))

    # Trace 2: Vốn / Tài sản (CAR)
    fig.add_trace(go.Bar(
        x=df['Bank'],
        y=df['CAR'],
        name='Vốn / Tài sản (CAR - %)',
        marker=dict(color=CAR_COLOR, opacity=0.9),
        text=df['CAR'],
        textposition='outside',
        texttemplate='%{text:.1f}%',
        hovertemplate="<b>%{x}</b><br>Vốn/Tài sản (CAR): %{y:.1f}%<extra></extra>"
    ))

    # Trace 3: Vốn / Cho vay (Equity_on_Loan)
    fig.add_trace(go.Bar(
        x=df['Bank'],
        y=df['Equity_on_Loan'],
        name='Vốn / Cho vay (%)',
        marker=dict(color=EQUITY_LOAN_COLOR, opacity=0.9),
        text=df['Equity_on_Loan'],
        textposition='outside',
        texttemplate='%{text:.1f}%',
        hovertemplate="<b>%{x}</b><br>Vốn/Cho vay: %{y:.1f}%<extra></extra>"
    ))

    # 3. Cập nhật Layout
    fig.update_layout(
        xaxis=dict(
            tickangle=-45,
            tickfont=dict(size=12, color=AXIS_COLOR),
            linecolor='#DDDDDD',
            showgrid=False
        ),
        yaxis=dict(
            title=dict(text='Tỷ lệ (%)', font=dict(color=AXIS_COLOR, size=14)),
            tickfont=dict(color=AXIS_COLOR),
            gridcolor='#EEEEEE',  # Lưới siêu nhạt
            zeroline=False
        ),

        barmode='group',
        height=600,  # Tăng chiều cao để chứa text bên ngoài
        legend=dict(
            orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1,
            font=dict(color=AXIS_COLOR, size=12)
        ),

        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#FFFFFF',  # Nền trắng sạch
        hovermode='closest',
        bargap=0.15  # Khoảng cách giữa các nhóm cột
    )

    return fig

# Mở file: modules/health_report.py
# Xóa hàm create_ldr_chart cũ (dòng 510) và thay bằng hàm này:

def create_ldr_chart(df_all_data, selected_bank, duration):
    """
    Biểu đồ xu hướng LDR (Loan to Deposit Ratio) theo thời gian
    """
    time_col = 'year' if duration == 'yearly' else 'range'
    bank_data = df_all_data[df_all_data['nganhang'] == selected_bank].sort_values(time_col)

    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=bank_data[time_col],
        y=bank_data['loanOnDeposit'] * 100, # Dữ liệu là tỷ lệ
        mode='lines+markers',
        name='LDR (%)',
        line=dict(color='#8B5CF6', width=3),
        marker=dict(size=8),
        fill='tozeroy',
        fillcolor='rgba(139, 92, 246, 0.1)'
    ))
    
    # Thêm vùng an toàn
    fig.add_hrect(y0=70, y1=85, fillcolor='green', opacity=0.1, 
                  annotation_text="Vùng an toàn (70-85%)", annotation_position="top left",
                  annotation=dict(font=dict(color='black')))
    
    fig.update_layout(
        xaxis=dict(tickfont=dict(size=10, color='black')),
        # ===== BẮT ĐẦU SỬA LỖI 'titlefont' =====
        yaxis=dict(
            title=dict(text='LDR (%)', font=dict(color='black')), 
            tickfont=dict(color='black')
        ),
        # ===== KẾT THÚC SỬA LỖI =====
        height=400,
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#F8F9FA',
        hovermode='x unified'
    )
    
    return fig

import plotly.graph_objects as go
import pandas as pd
# Đảm bảo đã import thư viện

import plotly.graph_objects as go
import pandas as pd
# Đảm bảo đã import thư viện
import plotly.graph_objects as go
import pandas as pd
# Đảm bảo đã import thư viện

def create_capital_structure_pie(metrics_df, selected_bank):
    """
    Biểu đồ cơ cấu vốn (Donut chart) - Phiên bản Tươi Tắn, Hiện Đại (Có tiêu đề căn giữa)
    """
    # Định nghĩa màu sắc Tươi Tắn và Hiện Đại
    EQUITY_COLOR = '#00BCD4'  # Xanh Aqua Sáng (Tỷ trọng Vốn)
    LIABILITY_COLOR = '#FFC107' # Vàng Nắng Ấm (Tỷ trọng Nợ)
    TITLE_COLOR = '#1A1A1A'
    FONT_FAMILY = 'Arial, sans-serif'

    # 1. Chuẩn bị dữ liệu
    try:
        bank_data = metrics_df[metrics_df['Bank'] == selected_bank].iloc[0]
        # Lấy CAR (Equity/Total Assets). Giả định đây là tỷ lệ phần trăm (vd: 10 cho 10%)
        car = bank_data.get('CAR', 10)
    except IndexError:
        # Xử lý nếu không tìm thấy ngân hàng
        return go.Figure().add_annotation(text=f"Không tìm thấy dữ liệu cho {selected_bank}",
                                          x=0.5, y=0.5, showarrow=False)

    # Tính toán tỷ lệ
    liability_ratio = 100 - car

    # 2. Tạo Biểu đồ Donut
    fig = go.Figure(data=[go.Pie(
        labels=['Vốn chủ sở hữu', 'Nợ phải trả'],
        values=[car, liability_ratio],
        marker=dict(colors=[EQUITY_COLOR, LIABILITY_COLOR], line=dict(color='#FFFFFF', width=2)),
        hole=.55,
        textinfo='percent',
        textfont=dict(size=15, color='#1A1A1A', family=FONT_FAMILY),
        hovertemplate='<b>%{label}</b><br>Tỷ lệ: %{value:.1f}%<extra></extra>',
        pull=[0.02, 0]
    )])

    # 3. Cập nhật Layout (ĐÃ CĂN GIỮA)
    fig.update_layout(
        title_text=f'<b>CƠ CẤU VỐN / TỔNG TÀI SẢN: {selected_bank}</b>',
        title_x=0.5, # <<< Đảm bảo tiêu đề căn giữa (đã có)
        title_font=dict(size=22, color=TITLE_COLOR, family=FONT_FAMILY, weight='bold'),
        height=480,
        paper_bgcolor='rgba(0,0,0,0)',
        showlegend=True,
        legend=dict(
            orientation='h', yanchor='bottom', y=-0.05, xanchor='center', x=0.5,
            font=dict(color=TITLE_COLOR, size=12)
        ),
        margin=dict(t=60, b=60, l=20, r=20)
    )

    # 4. Thêm Chú thích Tổng Quát ở giữa Donut
    fig.add_annotation(
        text=f"Vốn: <br><b>{car:.1f}%</b>",
        x=0.5, y=0.5,
        font=dict(size=26, color=EQUITY_COLOR, family=FONT_FAMILY, weight='bold'),
        showarrow=False,
        align='center'
    )

    return fig
# Dán đoạn code này vào cuối file modules/health_report.py

import plotly.graph_objects as go
from plotly.subplots import make_subplots


def create_health_trend_chart(trend_df, selected_bank):
    """
    Biểu đồ xu hướng sức khỏe tài chính theo thời gian - Phiên bản Tinh tế
    """
    bank_trend = trend_df[trend_df['Bank'] == selected_bank].sort_values('Period')

    # Định nghĩa màu sắc cao cấp
    HEALTH_COLOR = '#1E40AF'  # Xanh Navy Đậm
    ROE_COLOR = '#059669'  # Xanh Ngọc Tinh tế
    NPL_COLOR = '#EF4444'  # Đỏ Cảnh báo
    TITLE_COLOR = '#1F2937'
    AXIS_COLOR = '#6B7280'
    FONT_FAMILY = 'Arial, sans-serif'

    if len(bank_trend) == 0:
        fig = go.Figure()
        fig.add_annotation(text="Không có dữ liệu", xref="paper", yref="paper",
                           x=0.5, y=0.5, showarrow=False, font=dict(size=16, color=TITLE_COLOR))
        fig.update_layout(height=400, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='#FFFFFF')
        return fig

    fig = make_subplots(
        rows=2, cols=1,
        specs=[[{'secondary_y': False}], [{'secondary_y': True}]],
        vertical_spacing=0.15
    )

    # Trace 1 (Row 1): Health Score
    fig.add_trace(
        go.Scatter(
            x=bank_trend['Period'],
            y=bank_trend['Health_Score'],
            mode='lines+markers',
            name='Health Score',
            line=dict(color=HEALTH_COLOR, width=4),  # Đường dày, màu Navy
            marker=dict(size=9, color='white', line=dict(width=2, color=HEALTH_COLOR)),  # Marker rỗng viền màu
            fill='tozeroy',
            fillcolor='rgba(30, 64, 175, 0.15)',  # Vùng tô màu Navy nhạt
            hovertemplate="<b style='color:" + HEALTH_COLOR + "'>Score:</b> %{y:.1f}<extra></extra>"
        ),
        row=1, col=1
    )

    # Trace 2 (Row 2, Primary Y): ROE
    fig.add_trace(
        go.Scatter(
            x=bank_trend['Period'],
            y=bank_trend['ROE'],
            mode='lines+markers',
            name='ROE (%)',
            line=dict(color=ROE_COLOR, width=3),  # Màu Xanh Ngọc
            marker=dict(size=8, color=ROE_COLOR),
            hovertemplate="<b style='color:" + ROE_COLOR + "'>ROE:</b> %{y:.2f}%<extra></extra>"
        ),
        row=2, col=1
    )

    # Trace 3 (Row 2, Secondary Y): NPL
    fig.add_trace(
        go.Scatter(
            x=bank_trend['Period'],
            y=bank_trend['NPL'],
            mode='lines+markers',
            name='NPL (%)',
            line=dict(color=NPL_COLOR, width=3, dash='dot'),  # Đường chấm chấm cho rủi ro
            marker=dict(size=8, color=NPL_COLOR),
            hovertemplate="<b style='color:" + NPL_COLOR + "'>NPL:</b> %{y:.2f}%<extra></extra>"
        ),
        row=2, col=1, secondary_y=True
    )

    # Cập nhật Layout chung
    fig.update_layout(
        height=650,  # Tăng chiều cao
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#FFFFFF',  # Nền trắng sạch
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='left', x=0,
                    font=dict(color=AXIS_COLOR, size=11)),
        margin=dict(t=50, b=40, l=40, r=40)
    )

    # Cải thiện Trục Y và Lưới
    fig.update_yaxes(
        tickfont=dict(color=AXIS_COLOR, size=10, family=FONT_FAMILY),
        gridcolor='#F3F4F6',  # Lưới siêu nhạt
        title_font=dict(color=AXIS_COLOR, size=12),
        showgrid=True
    )

    # Áp dụng màu cho Trục Y Tên biểu đồ 1
    fig.update_yaxes(title_text="Điểm (0-100)", row=1, col=1, title=dict(font=dict(color=HEALTH_COLOR)),
                     tickfont=dict(color=HEALTH_COLOR))

    # Áp dụng màu cho Trục Y Tên biểu đồ 2 (ROE)
    fig.update_yaxes(title_text="ROE (%)", row=2, col=1, title=dict(font=dict(color=ROE_COLOR)),
                     tickfont=dict(color=ROE_COLOR), secondary_y=False)

    # Áp dụng màu cho Trục Y2 Tên biểu đồ 2 (NPL)
    fig.update_yaxes(title_text="NPL (%)", row=2, col=1, secondary_y=True,
                     title=dict(font=dict(color=NPL_COLOR)), tickfont=dict(color=NPL_COLOR),
                     showgrid=False)  # Ẩn lưới trục phụ để tránh rối

    # Cải thiện Trục X
    fig.update_xaxes(
        tickfont=dict(color=AXIS_COLOR, size=10, family=FONT_FAMILY),
        linecolor='#E5E7EB',
        showgrid=False
    )

    # Chỉ hiển thị năm có dữ liệu (Áp dụng cho trục X chung ở hàng dưới)
    try:
        periods = bank_trend['Period'].astype(int)
        years_with_data = sorted(periods.unique())
        fig.update_xaxes(
            tickmode='array',
            tickvals=years_with_data,
            ticktext=[str(y) for y in years_with_data],
            row=2, col=1
        )
    except:
        pass

    # Cải thiện tiêu đề phụ của subplot
    fig.for_each_annotation(lambda a: a.update(font=dict(size=14, color=TITLE_COLOR)))

    return fig