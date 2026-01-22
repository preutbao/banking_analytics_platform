# File: modules/visuals.py (Premium Professional Charts - PHIÊN BẢN HOÀN CHỈNH)
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================================
# BẢNG MÀU CHUYÊN NGHIỆP VÀ GRADIENT
# ============================================================================
COLORS = {
    'primary': '#3B82F6',
    'secondary': '#8B5CF6',
    'success': '#10B981',
    'warning': '#F59E0B',
    'danger': '#EF4444',
    'info': '#06B6D4',
    'dark': '#1E293B',
    'gradient': ['#3B82F6', '#8B5CF6', '#EC4899', '#F59E0B', '#10B981', '#06B6D4'],
    # Gradient cho Line Charts
    'line_gradients': {
        'blue': ['#DBEAFE', '#3B82F6', '#1E40AF'],
        'purple': ['#EDE9FE', '#8B5CF6', '#6D28D9'],
        'green': ['#D1FAE5', '#10B981', '#059669'],
        'orange': ['#FED7AA', '#F59E0B', '#D97706'],
        'red': ['#FEE2E2', '#EF4444', '#DC2626'],
        'cyan': ['#CFFAFE', '#06B6D4', '#0891B2']
    }
}

# ============================================================================
# TEMPLATE CHUNG - PREMIUM THEME
# ============================================================================
def _apply_premium_theme(fig, title):
    """Áp dụng theme premium với hiệu ứng 3D và bóng đổ cho tất cả biểu đồ"""
    fig.update_layout(
        # Title - Gradient Text Effect
        title={
            'text': f"<b style='background: linear-gradient(135deg, #1E40AF 0%, #3B82F6 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>{title}</b>",
            'y': 0.97,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'font': {
                'family': 'Inter, sans-serif',
                'size': 20,
                'color': '#1E293B'
            }
        },
        
        # Background
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#FFFFFF',
        
        # Font
        font={
            'family': 'Inter, sans-serif',
            'size': 12,
            'color': '#1E293B'
        },
        
        # Axes - Có bóng đổ
        xaxis={
            'showgrid': False,
            'showline': True,
            'linecolor': '#CBD5E1',
            'linewidth': 2,
            'tickfont': {'size': 11, 'color': '#0F172A', 'family': 'Inter'},
            'title': {'font': {'size': 13, 'color': '#0F172A', 'family': 'Inter'}},
            'mirror': True,
            'tickformat': 'd'  # 'd' = decimal integer (số nguyên)

        },
        yaxis={
            'showgrid': True,
            'gridcolor': '#F1F5F9',
            'gridwidth': 1,
            'showline': True,
            'linecolor': '#CBD5E1',
            'linewidth': 2,
            'tickfont': {'size': 11, 'color': '#0F172A', 'family': 'Inter'},
            'title': {'font': {'size': 13, 'color': '#0F172A', 'family': 'Inter'}},
            'mirror': True
        },
        
        # Hover - Hiệu ứng đẹp hơn
        hovermode='x unified',
        hoverlabel={
            'bgcolor': 'rgba(30, 41, 59, 0.95)',
            'font': {'size': 12, 'color': 'white', 'family': 'Inter'},
            'bordercolor': '#3B82F6',
            'align': 'left'
        },
        
        # Legend - Hiệu ứng nằm ngang với bóng đổ
        legend={
            'orientation': 'h',
            'yanchor': 'top',
            'y': -0.15,
            'xanchor': 'center',
            'x': 0.5,
            'bgcolor': 'rgba(255,255,255,0.98)',
            'bordercolor': '#CBD5E1',
            'borderwidth': 2,
            'font': {'size': 11, 'color': '#0F172A', 'family': 'Inter'}
        },
        
        # Margin
        margin=dict(t=80, b=100, l=70, r=40),
        
        # Size
        height=450
    )
    
    return fig

# ============================================================================
# PHẦN 1: HÀM TÍNH KPI (GIỮ NGUYÊN)
# ============================================================================
def _calculate_kpi(df, column_name, aggregation_method='mean', multiplier=1):
    try:
        if df.empty or column_name not in df.columns:
            return 0
        if aggregation_method == 'median':
            value = df[column_name].median() * multiplier
        else:
            value = df[column_name].mean() * multiplier
        return value
    except Exception as e:
        print(f"Lỗi KPI '{column_name}': {e}")
        return 0

def get_kpi_roa_val(df_final):
    return _calculate_kpi(df_final, "roa", 'mean', 100)

def get_kpi_roe_val(df_final):
    return _calculate_kpi(df_final, "roe", 'mean', 100)

def get_kpi_pe_val(df_final):
    return _calculate_kpi(df_final, "priceToEarning", 'median', 1)

def get_kpi_pb_val(df_final):
    return _calculate_kpi(df_final, "priceToBook", 'median', 1)

def get_kpi_tobinq_val(df_final):
    return _calculate_kpi(df_final, "Tobin_Q", 'mean', 1)

def get_kpi_cir_val(df_final):
    return _calculate_kpi(df_final, "costToIncome", 'mean', 100)

# ============================================================================
# PHẦN 2: BIỂU ĐỒ ĐƯỜNG - LINE CHARTS (PREMIUM 3D)
# ============================================================================
def _get_time_col(duration):
    return 'range' if duration == 'quarterly' else 'year'


# File: modules/visuals.py (Thay thế hàm plot_avg_tobinq_over_time cũ)

def plot_avg_tobinq_over_time(df_final, duration, start_limit=None, end_limit=None):
    """
    Biểu đồ Tobin's Q - BLOOMBERG EDITION (Kèm Dải Biến Động Thị Trường)
    """
    # 1. Xử lý dữ liệu: Tính Mean và Std (Độ lệch chuẩn)
    if 'range' in df_final.columns:
        time_col = 'range'
    elif 'year' in df_final.columns:
        time_col = 'year'
    else:
        time_col = df_final.columns[0]

    # Gom nhóm tính toán
    df_agg = df_final.groupby(time_col)['Tobin_Q'].agg(['mean', 'std']).reset_index()
    df_agg = df_agg.sort_values(time_col)

    # Xử lý dữ liệu thiếu (nếu có)
    df_agg['std'] = df_agg['std'].fillna(0)

    # Tạo biên trên và biên dưới cho dải biến động (Mean +/- 0.5 * Std)
    # Hệ số 0.5 để dải không quá rộng, nhìn thẩm mỹ hơn
    df_agg['upper'] = df_agg['mean'] + (df_agg['std'] * 0.5)
    df_agg['lower'] = df_agg['mean'] - (df_agg['std'] * 0.5)

    # Tìm đỉnh/đáy của đường trung bình
    max_point = df_agg.loc[df_agg['mean'].idxmax()]
    min_point = df_agg.loc[df_agg['mean'].idxmin()]

    fig = go.Figure()

    # === LAYER 1: DẢI BIẾN ĐỘNG (MARKET BAND) ===
    # Vẽ đường biên trên (Ẩn)
    fig.add_trace(go.Scatter(
        x=df_agg[time_col],
        y=df_agg['upper'],
        mode='lines',
        line=dict(width=0),
        showlegend=False,
        hoverinfo='skip'
    ))

    # Vẽ đường biên dưới và tô màu lên biên trên (Tạo vùng mây)
    fig.add_trace(go.Scatter(
        x=df_agg[time_col],
        y=df_agg['lower'],
        mode='lines',
        line=dict(width=0),
        fill='tonexty',  # Tô màu đến đường trace trước đó (biên trên)
        fillcolor='rgba(37, 99, 235, 0.15)',  # Màu xanh mờ ảo
        name='Dải biến động ngành',
        hoverinfo='skip'
    ))

    # === LAYER 2: ĐƯỜNG TRUNG BÌNH (MAIN LINE) ===
    fig.add_trace(go.Scatter(
        x=df_agg[time_col],
        y=df_agg['mean'],
        mode='lines+markers',
        name="Tobin's Q (TB)",
        line=dict(
            color='#1E40AF',  # Xanh Navy đậm
            width=3.5,
            shape='spline'  # Đường cong mượt
        ),
        marker=dict(
            size=6,
            color='white',
            line=dict(color='#1E40AF', width=2),
            symbol='circle'
        ),
        hovertemplate='<b>Năm %{x}</b><br>Tobin\'s Q: <b>%{y:.2f}</b><br><span style="color:gray">Biến động: ±%{customdata:.2f}</span><extra></extra>',
        customdata=df_agg['std']
    ))

    # === LAYER 3: HIGHLIGHTS (ĐỈNH & ĐÁY) ===
    # Nhãn Đỉnh (Badge Style)
    fig.add_annotation(
        x=max_point[time_col], y=max_point['mean'],
        text=f"MAX: {max_point['mean']:.2f}",
        showarrow=True, arrowhead=2, arrowsize=1, arrowwidth=2, arrowcolor='#10B981',
        ax=0, ay=-45,
        bgcolor='#10B981', bordercolor='white', borderwidth=2,
        font=dict(color='white', size=11, weight='bold', family='Inter'),
        opacity=1
    )

    # Nhãn Đáy
    fig.add_annotation(
        x=min_point[time_col], y=min_point['mean'],
        text=f"MIN: {min_point['mean']:.2f}",
        showarrow=True, arrowhead=2, arrowsize=1, arrowwidth=2, arrowcolor='#EF4444',
        ax=0, ay=45,
        bgcolor='#EF4444', bordercolor='white', borderwidth=2,
        font=dict(color='white', size=11, weight='bold', family='Inter'),
        opacity=1
    )
    # === CẤU HÌNH TRỤC X ===
    # Mặc định cấu hình trục X
    xaxis_config = dict(
        showgrid=False, 
        showline=True, 
        linecolor='#CBD5E1',
        tickfont=dict(family='Inter', color='#64748B')
    )

    if duration == 'yearly':
        # NẾU LÀ NĂM: Dùng Linear + Range thủ công từ Slicer
        # Điều này giúp biểu đồ KHÔNG bị zoom từ 0, mà zoom thẳng vào giai đoạn chọn
        xaxis_config.update({
            'type': 'linear', 
            'dtick': 1,  # Hiển thị từng năm một (không nhảy cóc)
            'range': [start_limit - 0.5, end_limit + 0.5] if start_limit and end_limit else None
        })
    else:
        # NẾU LÀ QUÝ: Dùng Category (như cũ) vì dạng chuỗi 'Q1-2020'
        xaxis_config.update({
            'type': 'category'
        })
    # === 4. LAYOUT CHUYÊN NGHIỆP ===
    fig.update_layout(
        title=dict(
            text="<b>📈 Diễn biến Định giá Tobin's Q Toàn Ngành</b>",
            x=0.02, y=0.95,  # Căn trái kiểu báo cáo tài chính
            xanchor='left',
            font=dict(size=20, family='Inter', color='#0F172A')
        ),
        legend=dict(
            orientation="h", y=1.1, x=1, xanchor='right',
            font=dict(size=11, color='#64748B')
        ),
        xaxis=xaxis_config,
        yaxis=dict(
            title='Hệ số Tobin\'s Q',
            title_font=dict(size=12, color='#64748B'),
            showgrid=True, gridcolor='#F1F5F9',
            zeroline=False,
            tickfont=dict(family='Inter', color='#64748B')
        ),
        # Các nút Zoom nhanh thời gian
        updatemenus=[
            dict(
                type="buttons",
                direction="right",
                active=0,
                x=1, y=-0.15,
                buttons=list([
                    dict(label="Tất cả", method="update", args=[{"visible": [True, True, True]}]),
                    dict(label="Xu hướng", method="update", args=[{"visible": [False, False, True]}]),
                ]),
            )
        ],
        height=500,
        margin=dict(l=20, r=20, t=80, b=60),
        paper_bgcolor='white',
        plot_bgcolor='white',
        hovermode='x unified'
    )

    return fig
    # ===== SỬA LỖI: Chỉ hiển thị năm có dữ liệu =====
    if duration == 'yearly':
        # Lấy danh sách năm có dữ liệu (đã sort)
        years_with_data = sorted(df_agg[time_col].astype(int).unique())
        
        fig.update_xaxes(
            tickmode='array',                          # Chế độ tick tùy chỉnh
            tickvals=years_with_data,                  # Chỉ hiển thị năm có dữ liệu
            ticktext=[str(y) for y in years_with_data], # Format dạng text
            title_text="<b>Thời gian</b>",
            range=[years_with_data[0] - 0.5, years_with_data[-1] + 0.5]
         )
    
    # ===== KẾT THÚC SỬA LỖI =====
    
    fig.update_yaxes(range=[0.9, 1.2])
    
    return fig
    # ===== KẾT THÚC CHỈNH SỬA =====


# File: modules/visuals.py

def plot_avg_roa_roe_over_time(df_final, duration, start_limit=None, end_limit=None):
    """
    Biểu đồ ROE & ROA - BLOOMBERG DUAL-AXIS EDITION
    Kết hợp: Dải biến động ROE (Trục Trái) + Xu hướng ROA (Trục Phải)
    """
    # 1. Xử lý dữ liệu tự động (Tìm cột thời gian)
    if 'range' in df_final.columns:
        time_col = 'range'
    elif 'year' in df_final.columns:
        time_col = 'year'
    else:
        time_col = df_final.columns[0]

    # Tính toán Mean và Std (Độ lệch chuẩn)
    # Nhân 100 để ra đơn vị %
    df_proc = df_final.copy()
    df_proc['roe_pct'] = df_proc['roe'] * 100
    df_proc['roa_pct'] = df_proc['roa'] * 100

    df_agg = df_proc.groupby(time_col)[['roe_pct', 'roa_pct']].agg(['mean', 'std']).reset_index()
    # Đặt lại tên cột cho dễ dùng
    df_agg.columns = [time_col, 'roe_mean', 'roe_std', 'roa_mean', 'roa_std']
    df_agg = df_agg.sort_values(time_col)
    df_agg = df_agg.fillna(0)

    # Tạo dải biến động cho ROE (Chỉ số chính - Market Band)
    df_agg['roe_upper'] = df_agg['roe_mean'] + (df_agg['roe_std'] * 0.5)
    df_agg['roe_lower'] = df_agg['roe_mean'] - (df_agg['roe_std'] * 0.5)

    fig = go.Figure()

    # =========================================================================
    # TRỤC 1 (TRÁI): ROE (Màu Xanh Dương - Blue)
    # =========================================================================

    # 1.1 Dải biến động ROE (Vùng mờ)
    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['roe_upper'],
        mode='lines', line=dict(width=0),
        showlegend=False, hoverinfo='skip'
    ))

    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['roe_lower'],
        mode='lines', line=dict(width=0),
        fill='tonexty',
        fillcolor='rgba(37, 99, 235, 0.12)',  # Blue mờ sang trọng
        name='Biến động ROE',
        hoverinfo='skip'
    ))

    # 1.2 Đường trung bình ROE (Đường chính)
    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['roe_mean'],
        mode='lines+markers',
        name='ROE (Vốn Chủ)',
        line=dict(color='#1E40AF', width=3.5, shape='spline'),  # Blue Navy đậm
        marker=dict(color='white', size=6, line=dict(color='#1E40AF', width=2)),
        hovertemplate='<b>ROE: %{y:.1f}%</b><br><span style="color:gray">Biến động: ±%{customdata:.1f}%</span><extra></extra>',
        customdata=df_agg['roe_std']
    ))

    # =========================================================================
    # TRỤC 2 (PHẢI): ROA (Màu Xanh Lá - Emerald)
    # =========================================================================

    # 2.1 Đường trung bình ROA (Đường phụ nhưng nổi bật)
    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['roa_mean'],
        mode='lines+markers',
        name='ROA (Tài Sản)',
        line=dict(color='#10B981', width=3, shape='spline', dash='solid'),  # Green Emerald
        marker=dict(color='white', size=6, symbol='diamond', line=dict(color='#10B981', width=2)),
        yaxis='y2',  # Gán vào trục Y thứ 2
        hovertemplate='<b>ROA: %{y:.2f}%</b><extra></extra>'
    ))

    # =========================================================================
    # ANNOTATIONS & LAYOUT (TỐI ƯU HÓA)
    # =========================================================================

    # Tìm đỉnh ROE cao nhất để gắn nhãn Highlight
    max_roe_idx = df_agg['roe_mean'].idxmax()
    max_val = df_agg.loc[max_roe_idx, 'roe_mean']
    max_time = df_agg.loc[max_roe_idx, time_col]

    fig.add_annotation(
        x=max_time, y=max_val,
        text=f"ROE Đỉnh: {max_val:.1f}%",
        showarrow=True, arrowhead=2, arrowcolor='#1E40AF',
        ax=0, ay=-45,
        bgcolor='#1E40AF', bordercolor='white', borderwidth=1,
        font=dict(color='white', size=10, weight='bold', family='Inter')
    )
    # Mặc định cấu hình trục X
    xaxis_config = dict(
        showgrid=False, 
        showline=True, 
        linecolor='#CBD5E1',
        tickfont=dict(family='Inter', color='#64748B')
    )

    if duration == 'yearly':
        # NẾU LÀ NĂM: Dùng Linear + Range thủ công từ Slicer
        # Điều này giúp biểu đồ KHÔNG bị zoom từ 0, mà zoom thẳng vào giai đoạn chọn
        xaxis_config.update({
            'type': 'linear', 
            'dtick': 1,  # Hiển thị từng năm một (không nhảy cóc)
            'range': [start_limit - 0.5, end_limit + 0.5] if start_limit and end_limit else None
        })
    else:
        # NẾU LÀ QUÝ: Dùng Category (như cũ) vì dạng chuỗi 'Q1-2020'
        xaxis_config.update({
            'type': 'category'
        })
    fig.update_layout(
        title=dict(
            text="<b>💰 Hiệu quả Sinh lời Kép: ROE & ROA</b>",
            x=0.02, y=0.95, xanchor='left',
            font=dict(size=20, family='Inter', color='#0F172A')
        ),
        legend=dict(
            orientation="h", y=1.12, x=1, xanchor='right',
            font=dict(size=11, color='#64748B'),
            bgcolor='rgba(255,255,255,0.5)'
        ),
        xaxis=xaxis_config,
        # --- CẤU HÌNH TRỤC Y KÉP ---
        # Trục Y1 (Trái) - Dành cho ROE (Biên độ lớn ~20%)
        yaxis=dict(
            title='ROE (%)',
            title_font=dict(color='#1E40AF', family='Inter', weight='bold'),
            tickfont=dict(color='#1E40AF', family='Inter'),
            showgrid=True, gridcolor='#F1F5F9',
            zeroline=False
        ),
        # Trục Y2 (Phải) - Dành cho ROA (Biên độ nhỏ ~1-2%)
        yaxis2=dict(
            title='ROA (%)',
            title_font=dict(color='#10B981', family='Inter', weight='bold'),
            tickfont=dict(color='#10B981', family='Inter'),
            overlaying='y',  # Đè lên trục Y1
            side='right',  # Nằm bên phải
            showgrid=False,  # Tắt lưới trục phải để đỡ rối mắt
            zeroline=False
        ),
        hovermode='x unified',  # Hover hiện thông tin cả 2 trục
        height=500,
        margin=dict(l=20, r=20, t=80, b=50),
        paper_bgcolor='white',
        plot_bgcolor='white'
    )

    return fig
    # ===== KẾT THÚC =====
    
    return _apply_premium_theme(fig, "💎 ROA & ROE Trung bình theo thời gian")


# File: modules/visuals.py

def plot_avg_pe_pb_over_time(df_final, duration, start_limit=None, end_limit=None):
    """
    Biểu đồ P/E & P/B - VALUATION MASTERPIECE (Dual Axis)
    Màu sắc: Amber (P/E) & Violet (P/B)
    """
    if 'range' in df_final.columns:
        time_col = 'range'
    elif 'year' in df_final.columns:
        time_col = 'year'
    else:
        time_col = df_final.columns[0]

    # Tính Mean và Std
    df_agg = df_final.groupby(time_col)[['priceToEarning', 'priceToBook']].agg(['mean', 'std']).reset_index()
    df_agg.columns = [time_col, 'pe_mean', 'pe_std', 'pb_mean', 'pb_std']
    df_agg = df_agg.sort_values(time_col)
    df_agg = df_agg.fillna(0)

    # Tạo dải biến động cho P/E (Chỉ số biến động mạnh nhất)
    df_agg['pe_upper'] = df_agg['pe_mean'] + (df_agg['pe_std'] * 0.5)
    df_agg['pe_lower'] = df_agg['pe_mean'] - (df_agg['pe_std'] * 0.5)

    fig = go.Figure()

    # =========================================================================
    # TRỤC 1 (TRÁI): P/E (Màu Cam Hổ Phách - Amber)
    # =========================================================================

    # 1.1 Dải biến động P/E
    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['pe_upper'],
        mode='lines', line=dict(width=0),
        showlegend=False, hoverinfo='skip'
    ))

    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['pe_lower'],
        mode='lines', line=dict(width=0),
        fill='tonexty',
        fillcolor='rgba(245, 158, 11, 0.15)',  # Cam nhạt mờ ảo
        name='Biến động P/E',
        hoverinfo='skip'
    ))

    # 1.2 Đường trung bình P/E
    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['pe_mean'],
        mode='lines+markers',
        name='P/E (Lợi nhuận)',
        line=dict(color='#D97706', width=3.5, shape='spline'),  # Amber 600
        marker=dict(
            color='white', size=7,
            line=dict(color='#D97706', width=2),
            symbol='square'  # Hình vuông cho P/E
        ),
        hovertemplate='<b>P/E: %{y:.2f}x</b><br><span style="color:gray">Biến động: ±%{customdata:.2f}</span><extra></extra>',
        customdata=df_agg['pe_std']
    ))

    # =========================================================================
    # TRỤC 2 (PHẢI): P/B (Màu Tím Hoàng Gia - Violet)
    # =========================================================================

    # 2.1 Đường trung bình P/B
    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['pb_mean'],
        mode='lines+markers',
        name='P/B (Sổ sách)',
        line=dict(color='#7C3AED', width=3, shape='spline', dash='solid'),  # Violet 600
        marker=dict(
            color='white', size=7,
            symbol='diamond',  # Hình thoi cho P/B
            line=dict(color='#7C3AED', width=2)
        ),
        yaxis='y2',  # Gán vào trục Y thứ 2
        hovertemplate='<b>P/B: %{y:.2f}x</b><extra></extra>'
    ))

    # =========================================================================
    # ANNOTATIONS & LAYOUT
    # =========================================================================

    # Tìm điểm P/E hấp dẫn nhất (Thấp nhất = Rẻ nhất)
    min_pe_idx = df_agg['pe_mean'].idxmin()
    min_pe_val = df_agg.loc[min_pe_idx, 'pe_mean']
    min_pe_time = df_agg.loc[min_pe_idx, time_col]

    fig.add_annotation(
        x=min_pe_time, y=min_pe_val,
        text=f"Định giá rẻ nhất:\nP/E = {min_pe_val:.1f}x",
        showarrow=True, arrowhead=2, arrowcolor='#D97706',
        ax=0, ay=45,  # Đẩy xuống dưới
        bgcolor='#FFFBEB', bordercolor='#D97706', borderwidth=1,
        font=dict(color='#D97706', size=10, weight='bold', family='Inter')
    )
    xaxis_config = dict(
        showgrid=False, 
        showline=True, 
        linecolor='#CBD5E1',
        tickfont=dict(family='Inter', color='#64748B')
    )
    if duration == 'yearly':
        # NẾU LÀ NĂM: Dùng Linear + Range thủ công từ Slicer
        # Điều này giúp biểu đồ KHÔNG bị zoom từ 0, mà zoom thẳng vào giai đoạn chọn
        xaxis_config.update({
            'type': 'linear', 
            'dtick': 1,  # Hiển thị từng năm một (không nhảy cóc)
            'range': [start_limit - 0.5, end_limit + 0.5] if start_limit and end_limit else None
        })
    else:
        # NẾU LÀ QUÝ: Dùng Category (như cũ) vì dạng chuỗi 'Q1-2020'
        xaxis_config.update({
            'type': 'category'
        })
    fig.update_layout(
        title=dict(
            text="<b>💎 Định giá Thị trường: P/E & P/B</b>",
            x=0.02, y=0.95, xanchor='left',
            font=dict(size=20, family='Inter', color='#0F172A')
        ),
        legend=dict(
            orientation="h", y=1.12, x=1, xanchor='right',
            font=dict(size=11, color='#64748B'),
            bgcolor='rgba(255,255,255,0.5)'
        ),
        xaxis=xaxis_config,
        # --- CẤU HÌNH TRỤC Y KÉP ---
        # Trục Y1 (Trái) - P/E (Màu Cam)
        yaxis=dict(
            title='P/E Ratio (lần)',
            title_font=dict(color='#D97706', family='Inter', weight='bold'),
            tickfont=dict(color='#D97706', family='Inter'),
            showgrid=True, gridcolor='#F1F5F9',
            zeroline=False
        ),
        # Trục Y2 (Phải) - P/B (Màu Tím)
        yaxis2=dict(
            title='P/B Ratio (lần)',
            title_font=dict(color='#7C3AED', family='Inter', weight='bold'),
            tickfont=dict(color='#7C3AED', family='Inter'),
            overlaying='y',
            side='right',
            showgrid=False,
            zeroline=False
        ),
        hovermode='x unified',
        height=500,
        margin=dict(l=20, r=20, t=80, b=50),
        paper_bgcolor='white',
        plot_bgcolor='white'
    )
    return fig


# File: modules/visuals.py

def plot_avg_bank_vars_over_time(df_final, duration, start_limit=None, end_limit=None):
    """
    Biểu đồ LDR & CIR - EFFICIENCY MASTERPIECE (Dual Axis)
    Màu sắc: Cyan (LDR) & Rose (CIR)
    """
    # 1. Xử lý dữ liệu
    if 'range' in df_final.columns:
        time_col = 'range'
    elif 'year' in df_final.columns:
        time_col = 'year'
    else:
        time_col = df_final.columns[0]

    # Tính Mean và Std
    df_proc = df_final.copy()
    df_proc['ldr_pct'] = df_proc['loanOnDeposit'] * 100
    df_proc['cir_pct'] = df_proc['costToIncome'] * 100

    df_agg = df_proc.groupby(time_col)[['ldr_pct', 'cir_pct']].agg(['mean', 'std']).reset_index()
    df_agg.columns = [time_col, 'ldr_mean', 'ldr_std', 'cir_mean', 'cir_std']
    df_agg = df_agg.sort_values(time_col)
    df_agg = df_agg.fillna(0)

    # Tạo dải biến động cho LDR (Chỉ số thanh khoản quan trọng)
    df_agg['ldr_upper'] = df_agg['ldr_mean'] + (df_agg['ldr_std'] * 0.5)
    df_agg['ldr_lower'] = df_agg['ldr_mean'] - (df_agg['ldr_std'] * 0.5)

    fig = go.Figure()

    # =========================================================================
    # TRỤC 1 (TRÁI): LDR (Màu Xanh Ngọc - Cyan)
    # =========================================================================

    # 1.1 Dải biến động LDR
    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['ldr_upper'],
        mode='lines', line=dict(width=0),
        showlegend=False, hoverinfo='skip'
    ))

    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['ldr_lower'],
        mode='lines', line=dict(width=0),
        fill='tonexty',
        fillcolor='rgba(6, 182, 212, 0.15)',  # Cyan mờ
        name='Biến động LDR',
        hoverinfo='skip'
    ))

    # 1.2 Đường trung bình LDR
    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['ldr_mean'],
        mode='lines+markers',
        name='LDR (Thanh khoản)',
        line=dict(color='#0891B2', width=3.5, shape='spline'),  # Cyan 600
        marker=dict(
            color='white', size=7,
            line=dict(color='#0891B2', width=2),
            symbol='circle'
        ),
        hovertemplate='<b>LDR: %{y:.2f}%</b><br><span style="color:gray">Biến động: ±%{customdata:.2f}%</span><extra></extra>',
        customdata=df_agg['ldr_std']
    ))

    # =========================================================================
    # TRỤC 2 (PHẢI): CIR (Màu Hồng Đỏ - Rose)
    # =========================================================================

    # 2.1 Đường trung bình CIR
    fig.add_trace(go.Scatter(
        x=df_agg[time_col], y=df_agg['cir_mean'],
        mode='lines+markers',
        name='CIR (Chi phí)',
        line=dict(color='#E11D48', width=3, shape='spline', dash='dash'),  # Rose 600, nét đứt
        marker=dict(
            color='white', size=7,
            symbol='hexagon',  # Hình lục giác cho CIR
            line=dict(color='#E11D48', width=2)
        ),
        yaxis='y2',  # Gán vào trục Y thứ 2
        hovertemplate='<b>CIR: %{y:.2f}%</b><extra></extra>'
    ))

    # =========================================================================
    # ANNOTATIONS & LAYOUT
    # =========================================================================

    # Tìm điểm CIR thấp nhất (Hiệu quả nhất - Càng thấp càng tốt)
    min_cir_idx = df_agg['cir_mean'].idxmin()
    min_cir_val = df_agg.loc[min_cir_idx, 'cir_mean']
    min_cir_time = df_agg.loc[min_cir_idx, time_col]

    fig.add_annotation(
        x=min_cir_time, y=min_cir_val,
        text=f"Hiệu quả nhất:\nCIR = {min_cir_val:.1f}%",
        showarrow=True, arrowhead=2, arrowcolor='#E11D48',
        ax=0, ay=45,  # Đẩy xuống dưới
        yref='y2',  # Tham chiếu theo trục Y2 (CIR)
        bgcolor='#FFF1F2', bordercolor='#E11D48', borderwidth=1,
        font=dict(color='#E11D48', size=10, weight='bold', family='Inter')
    )
    # === CẤU HÌNH TRỤC X ===
    xaxis_config = dict(showgrid=False)
    if duration == 'yearly' and start_limit and end_limit:
        xaxis_config.update({'type': 'linear', 'dtick': 1, 'range': [start_limit - 0.5, end_limit + 0.5]})
    else:
        xaxis_config.update({'type': 'category'})
    fig.update_layout(
        title=dict(
            text="<b>⚡ Hiệu quả Hoạt động: LDR & CIR</b>",
            x=0.02, y=0.95, xanchor='left',
            font=dict(size=20, family='Inter', color='#0F172A')
        ),
        legend=dict(
            orientation="h", y=1.12, x=1, xanchor='right',
            font=dict(size=11, color='#64748B'),
            bgcolor='rgba(255,255,255,0.5)'
        ),
        xaxis=xaxis_config,
        # --- CẤU HÌNH TRỤC Y KÉP ---
        # Trục Y1 (Trái) - LDR (Cyan)
        yaxis=dict(
            title='LDR - Dư nợ/Huy động (%)',
            title_font=dict(color='#0891B2', family='Inter', weight='bold'),
            tickfont=dict(color='#0891B2', family='Inter'),
            showgrid=True, gridcolor='#F1F5F9',
            zeroline=False
        ),
        # Trục Y2 (Phải) - CIR (Rose)
        yaxis2=dict(
            title='CIR - Chi phí/Thu nhập (%)',
            title_font=dict(color='#E11D48', family='Inter', weight='bold'),
            tickfont=dict(color='#E11D48', family='Inter'),
            overlaying='y',
            side='right',
            showgrid=False,
            zeroline=False
        ),
        hovermode='x unified',
        height=500,
        margin=dict(l=20, r=20, t=80, b=50),
        paper_bgcolor='white',
        plot_bgcolor='white'
    )

    return fig

# ============================================================================
def plot_scatter_roa_tobinq(df_final):
    """
    Biểu đồ phân tán ROA vs Tobin's Q
    Style: CLEAN LOOK (Hiển thị thời gian trong Tooltip)
    """
    # --- 1. XỬ LÝ DỮ LIỆU ---
    df = df_final.copy()
    df.columns = [c.strip().lower() for c in df.columns]

    col_bank = next((c for c in df.columns if c in ['bank', 'nganhang', 'ticker', 'symbol']), None)
    col_roa = next((c for c in df.columns if c in ['roa', 'roa (tb)', 'return on assets']), None)
    col_tobin = next((c for c in df.columns if 'tobin' in c), None)
    
    # Tự động xác định cột thời gian (ưu tiên 'range' cho quý, 'year' cho năm)
    col_time = 'range' if 'range' in df.columns else 'year'

    if not col_bank or not col_roa or not col_tobin:
        return go.Figure().add_annotation(text="⚠️ Thiếu dữ liệu", showarrow=False)

    df['x_val'] = pd.to_numeric(df[col_roa], errors='coerce') * 100
    df['y_val'] = pd.to_numeric(df[col_tobin], errors='coerce')
    df['name_val'] = df[col_bank]
    df['time_val'] = df[col_time]  # Lưu giá trị thời gian
    
    df = df.dropna(subset=['x_val', 'y_val'])

    # Lọc ngoại lai
    q_low_x, q_high_x = df['x_val'].quantile(0.05), df['x_val'].quantile(0.95)
    q_low_y, q_high_y = df['y_val'].quantile(0.05), df['y_val'].quantile(0.95)

    df_clean = df[
        (df['x_val'] >= q_low_x) & (df['x_val'] <= q_high_x) &
        (df['y_val'] >= q_low_y) & (df['y_val'] <= q_high_y)
    ]
    if len(df_clean) < 5: df_clean = df
    df_clean = df_clean.sort_values('x_val')

    # Tính toán trục
    mid_x, mid_y = df_clean['x_val'].median(), df_clean['y_val'].median()
    x_min, x_max = df_clean['x_val'].min() * 0.9, df_clean['x_val'].max() * 1.1
    y_min, y_max = df_clean['y_val'].min() * 0.9, df_clean['y_val'].max() * 1.1

    fig = go.Figure()

    # --- 2. VẼ NỀN MÀU ---
    zones = [
        dict(x0=mid_x, y0=mid_y, x1=x_max, y1=y_max, c="rgba(209, 250, 229, 0.4)"), 
        dict(x0=mid_x, y0=y_min, x1=x_max, y1=mid_y, c="rgba(219, 234, 254, 0.4)"), 
        dict(x0=x_min, y0=mid_y, x1=mid_x, y1=y_max, c="rgba(254, 243, 199, 0.4)"), 
        dict(x0=x_min, y0=y_min, x1=mid_x, y1=mid_y, c="rgba(241, 245, 249, 0.4)") 
    ]
    for z in zones:
        fig.add_shape(type="rect", x0=z['x0'], y0=z['y0'], x1=z['x1'], y1=z['y1'], fillcolor=z['c'], layer="below", line_width=0)

    fig.add_vline(x=mid_x, line_width=1, line_color="#94A3B8", line_dash="dash")
    fig.add_hline(y=mid_y, line_width=1, line_color="#94A3B8", line_dash="dash")

    # --- 3. VẼ BONG BÓNG (CÓ TOOLTIP THỜI GIAN) ---
    fig.add_trace(go.Scatter(
        x=df_clean['x_val'],
        y=df_clean['y_val'],
        mode='markers', 
        text=df_clean['name_val'], 
        marker=dict(
            size=15, # Tăng size một chút cho dễ hover
            color=df_clean['y_val'],
            colorscale='Turbo',
            showscale=False,
            line=dict(color='white', width=1.5),
            opacity=0.9
        ),
        # --- PHẦN QUAN TRỌNG: THÊM THỜI GIAN VÀO TOOLTIP ---
        customdata=df_clean['time_val'], # Truyền dữ liệu thời gian vào customdata
        hovertemplate=(
            "<b>🏦 %{text}</b> <span style='color:gray'>(%{customdata})</span><br>" + # Hiển thị Tên Bank (Năm/Quý)
            "---------------<br>" +
            "📈 ROA: <b>%{x:.2f}%</b><br>" +
            "💰 Tobin's Q: <b>%{y:.2f}</b><br>" +
            "<extra></extra>"
        )
    ))

    # --- 4. NHÃN ---
    labels = [
        dict(x=x_max, y=y_max, t="DẪN ĐẦU", c="#059669", ax="right", ay="top"),
        dict(x=x_max, y=y_min, t="TIỀM NĂNG", c="#2563EB", ax="right", ay="bottom"),
        dict(x=x_min, y=y_max, t="GIÁ CAO", c="#D97706", ax="left", ay="top"),
        dict(x=x_min, y=y_min, t="CẦN CẢI THIỆN", c="#64748B", ax="left", ay="bottom")
    ]
    for l in labels:
        fig.add_annotation(x=l['x'], y=l['y'], text=l['t'], showarrow=False, xanchor=l['ax'], yanchor=l['ay'], font=dict(size=10, color=l['c'], weight="bold"), bgcolor="rgba(255,255,255,0.6)", borderpad=3)

    # --- 5. LAYOUT ---
    fig.update_layout(
        title=dict(text="<b>VỊ THẾ CẠNH TRANH (ROA vs TOBIN'S Q)</b>", font=dict(size=15, color="#1E293B")),
        xaxis=dict(title="<b>ROA (%)</b>", showgrid=False, range=[x_min, x_max]),
        yaxis=dict(title="<b>Tobin's Q</b>", showgrid=False, range=[y_min, y_max]),
        plot_bgcolor='white', height=550,
        margin=dict(t=60, b=40, l=40, r=40),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family="Inter")
    )

    return fig

def plot_scatter_size_tobinq(df_final):
    """
    Biểu đồ phân tán SIZE (Quy mô) vs Tobin's Q
    Style: CLEAN LOOK (Hiển thị thời gian trong Tooltip)
    """
    # --- 1. XỬ LÝ DỮ LIỆU ---
    df = df_final.copy()
    df.columns = [c.strip().lower() for c in df.columns]

    col_bank = next((c for c in df.columns if c in ['bank', 'nganhang', 'ticker', 'symbol']), None)
    col_size = next((c for c in df.columns if c in ['size', 'quy_mo', 'log_ta', 'total_assets_log']), None)
    col_tobin = next((c for c in df.columns if 'tobin' in c), None)
    
    # Tự động xác định cột thời gian
    col_time = 'range' if 'range' in df.columns else 'year'

    if not col_bank or not col_size or not col_tobin:
        return go.Figure().add_annotation(text="⚠️ Thiếu dữ liệu SIZE hoặc Tobin's Q", showarrow=False)

    df['x_val'] = pd.to_numeric(df[col_size], errors='coerce')
    df['y_val'] = pd.to_numeric(df[col_tobin], errors='coerce')
    df['name_val'] = df[col_bank]
    df['time_val'] = df[col_time] # Lưu giá trị thời gian
    
    df = df.dropna(subset=['x_val', 'y_val'])

    # --- LỌC NGOẠI LAI ---
    q_low_x, q_high_x = df['x_val'].quantile(0.05), df['x_val'].quantile(0.95)
    q_low_y, q_high_y = df['y_val'].quantile(0.05), df['y_val'].quantile(0.95)

    df_clean = df[
        (df['x_val'] >= q_low_x) & (df['x_val'] <= q_high_x) &
        (df['y_val'] >= q_low_y) & (df['y_val'] <= q_high_y)
    ]
    if len(df_clean) < 5: df_clean = df
    df_clean = df_clean.sort_values('x_val')

    # Tính toán trục
    mid_x, mid_y = df_clean['x_val'].median(), df_clean['y_val'].median()
    x_min, x_max = df_clean['x_val'].min() * 0.95, df_clean['x_val'].max() * 1.05 
    y_min, y_max = df_clean['y_val'].min() * 0.9, df_clean['y_val'].max() * 1.1

    fig = go.Figure()

    # --- 2. VẼ NỀN MÀU ---
    zones = [
        dict(x0=mid_x, y0=mid_y, x1=x_max, y1=y_max, c="rgba(209, 250, 229, 0.4)"), 
        dict(x0=mid_x, y0=y_min, x1=x_max, y1=mid_y, c="rgba(219, 234, 254, 0.4)"), 
        dict(x0=x_min, y0=mid_y, x1=mid_x, y1=y_max, c="rgba(254, 243, 199, 0.4)"), 
        dict(x0=x_min, y0=y_min, x1=mid_x, y1=mid_y, c="rgba(241, 245, 249, 0.4)") 
    ]
    for z in zones:
        fig.add_shape(type="rect", x0=z['x0'], y0=z['y0'], x1=z['x1'], y1=z['y1'], fillcolor=z['c'], layer="below", line_width=0)

    fig.add_vline(x=mid_x, line_width=1, line_color="#94A3B8", line_dash="dash")
    fig.add_hline(y=mid_y, line_width=1, line_color="#94A3B8", line_dash="dash")

    # --- 3. VẼ BONG BÓNG (CÓ TOOLTIP THỜI GIAN) ---
    fig.add_trace(go.Scatter(
        x=df_clean['x_val'],
        y=df_clean['y_val'],
        mode='markers', 
        text=df_clean['name_val'],
        marker=dict(
            size=15,
            color=df_clean['y_val'], 
            colorscale='Turbo', 
            showscale=False,
            line=dict(color='white', width=1.5),
            opacity=0.9,
            symbol='circle'
        ),
        # --- PHẦN QUAN TRỌNG: THÊM THỜI GIAN VÀO TOOLTIP ---
        customdata=df_clean['time_val'],
        hovertemplate=(
            "<b>🏦 %{text}</b> <span style='color:gray'>(%{customdata})</span><br>" +
            "---------------<br>" +
            "📊 SIZE (Log): <b>%{x:.2f}</b><br>" +
            "💰 Tobin's Q: <b>%{y:.2f}</b><br>" +
            "<extra></extra>"
        )
    ))

    # --- 4. NHÃN ---
    labels = [
        dict(x=x_max, y=y_max, t="BLUE CHIPS", c="#059669", ax="right", ay="top"),
        dict(x=x_max, y=y_min, t="GIÁ TRỊ", c="#2563EB", ax="right", ay="bottom"),
        dict(x=x_min, y=y_max, t="TĂNG TRƯỞNG", c="#D97706", ax="left", ay="top"),
        dict(x=x_min, y=y_min, t="QUY MÔ NHỎ", c="#64748B", ax="left", ay="bottom")
    ]
    for l in labels:
        fig.add_annotation(x=l['x'], y=l['y'], text=l['t'], showarrow=False, xanchor=l['ax'], yanchor=l['ay'], font=dict(size=10, color=l['c'], weight="bold"), bgcolor="rgba(255,255,255,0.6)", borderpad=3)

    # --- 5. LAYOUT ---
    fig.update_layout(
        title=dict(text="<b>TƯƠNG QUAN QUY MÔ (SIZE) vs ĐỊNH GIÁ (TOBIN'S Q)</b>", font=dict(size=15, color="#1E293B")),
        xaxis=dict(title="<b>Quy mô (Log Assets)</b>", showgrid=False, range=[x_min, x_max]),
        yaxis=dict(title="<b>Tobin's Q</b>", showgrid=False, range=[y_min, y_max]),
        plot_bgcolor='white', height=550,
        margin=dict(t=60, b=40, l=40, r=40),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family="Inter")
    )

    return fig

# ============================================================================
# PHẦN 4: BIỂU ĐỒ HỘP - BOX PLOTS (PREMIUM 3D BOX)
# ============================================================================
import plotly.graph_objects as go
import plotly.colors as pc
import pandas as pd
import numpy as np


# --- HÀM TẠO MÀU CẦU VỒNG (TURBO) ---
# File: modules/visuals.py (khoảng dòng 1003)

def get_turbo_colors(n):
    # Xử lý trường hợp n = 1 để tránh lỗi chia cho 0
    if n <= 0:
        return [] # Trả về list rỗng nếu không có phần tử
    elif n == 1:
        # Nếu chỉ có 1 phần tử, trả về 1 màu duy nhất (ví dụ: màu xanh mặc định)
        # Bạn có thể chọn bất kỳ màu hex nào ở đây.
        return ['#3B82F6'] # Ví dụ: màu xanh Streamlit/Blue Light
    else:
        # Trường hợp n > 1, thực hiện tạo dải màu như bình thường
        return pc.sample_colorscale('Turbo', [i / (n - 1) for i in range(n)])

def plot_boxplot_tobinq_by_bank(df_final):
    """
    Box plot Tobin's Q theo ngân hàng
    Style: RAINBOW SORTED (Sắp xếp theo giá trị + Màu rực rỡ)
    """
    # 1. Chuẩn bị dữ liệu & Tự động tìm cột
    df = df_final.copy()
    df.columns = [c.strip().lower() for c in df.columns]

    col_bank = next((c for c in df.columns if c in ['bank', 'nganhang', 'ticker', 'symbol']), None)
    col_val = next((c for c in df.columns if 'tobin' in c), None)

    if not col_bank or not col_val:
        return go.Figure().add_annotation(text="⚠️ Thiếu dữ liệu", showarrow=False)

    df['val'] = pd.to_numeric(df[col_val], errors='coerce')
    df = df.dropna(subset=['val'])

    # 2. SẮP XẾP THEO TRUNG VỊ (Từ thấp đến cao) -> Tạo hiệu ứng bậc thang
    median_vals = df.groupby(col_bank)['val'].median().sort_values()
    sorted_banks = median_vals.index.tolist()

    # 3. TẠO BẢNG MÀU TURBO (Mỗi ngân hàng 1 màu)
    colors = get_turbo_colors(len(sorted_banks))

    fig = go.Figure()

    for i, bank in enumerate(sorted_banks):
        bank_data = df[df[col_bank] == bank]['val']
        color = colors[i]

        # Vẽ Boxplot kết hợp Scatter (Jitter)
        fig.add_trace(go.Box(
            y=bank_data,
            name=bank,
            boxmean=True,  # Hiện đường trung bình (nét đứt)
            marker=dict(
                color=color,
                opacity=0.7,
                size=3,  # Chấm nhỏ biểu diễn dữ liệu thực
                line=dict(width=0)
            ),
            line=dict(color=color, width=2),
            fillcolor='white',  # Nền trắng để màu viền nổi bật
            boxpoints='all',  # Hiện tất cả điểm dữ liệu (quan trọng)
            jitter=0.5,  # Rải điểm ra cho đẹp
            pointpos=-1.8,  # Đẩy điểm sang trái
            hovertemplate=f"<b>{bank}</b><br>Tobin's Q: %{{y:.3f}}<extra></extra>"
        ))

    # 4. Layout
    fig.update_layout(
        title=dict(
            text="<b>PHÂN BỐ ĐỊNH GIÁ (TOBIN'S Q) THEO NGÂN HÀNG</b>",
            font=dict(size=15, color="#1E293B")
        ),
        xaxis=dict(tickangle=-45, tickfont=dict(size=11, weight='bold')),
        yaxis=dict(title="<b>Tobin's Q</b>", showgrid=True, gridcolor='#F1F5F9'),
        showlegend=False,
        plot_bgcolor='white',
        height=600,
        margin=dict(t=60, b=80, l=50, r=20)
    )

    return fig


def plot_boxplot_roa_by_bank(df_final):
    """
    Box plot ROA theo ngân hàng
    Style: RAINBOW SORTED (Đồng bộ phong cách)
    """
    # 1. Chuẩn bị dữ liệu
    df = df_final.copy()
    df.columns = [c.strip().lower() for c in df.columns]

    col_bank = next((c for c in df.columns if c in ['bank', 'nganhang', 'ticker', 'symbol']), None)
    col_val = next((c for c in df.columns if c in ['roa', 'roa (tb)', 'return on assets']), None)

    if not col_bank or not col_val:
        return go.Figure().add_annotation(text="⚠️ Thiếu dữ liệu", showarrow=False)

    df['val'] = pd.to_numeric(df[col_val], errors='coerce') * 100  # %
    df = df.dropna(subset=['val'])

    # 2. Sắp xếp theo Median
    median_vals = df.groupby(col_bank)['val'].median().sort_values()
    sorted_banks = median_vals.index.tolist()

    # 3. Tạo bảng màu Turbo
    colors = get_turbo_colors(len(sorted_banks))

    fig = go.Figure()

    for i, bank in enumerate(sorted_banks):
        bank_data = df[df[col_bank] == bank]['val']
        color = colors[i]

        fig.add_trace(go.Box(
            y=bank_data,
            name=bank,
            boxmean=True,
            marker=dict(
                color=color,
                opacity=0.7,
                size=3,
                line=dict(width=0)
            ),
            line=dict(color=color, width=2),
            fillcolor='white',
            boxpoints='all',
            jitter=0.5,
            pointpos=-1.8,
            hovertemplate=f"<b>{bank}</b><br>ROA: %{{y:.2f}}%<extra></extra>"
        ))

    # 4. Layout
    fig.update_layout(
        title=dict(
            text="<b>PHÂN BỐ HIỆU SUẤT (ROA) THEO NGÂN HÀNG</b>",
            font=dict(size=15, color="#1E293B")
        ),
        xaxis=dict(tickangle=-45, tickfont=dict(size=11, weight='bold')),
        yaxis=dict(title="<b>ROA (%)</b>", showgrid=True, gridcolor='#F1F5F9'),
        showlegend=False,
        plot_bgcolor='white',
        height=600,
        margin=dict(t=60, b=80, l=50, r=20)
    )

    return fig


def create_investment_table(df_summary):
    """
    Tạo bảng Khuyến nghị Đầu tư - PHIÊN BẢN MASTERPIECE (Đã Fix lỗi NaN)
    """
    df = df_summary.copy()

    # --- 1. HELPER: TẠO THANH PROGRESS BAR BẰNG KÝ TỰ ---
    def create_bar(score):
        if pd.isna(score): return ""
        normalized = int(score / 10)
        bar = "▰" * normalized + "▱" * (10 - normalized)
        color = "#10B981" if score >= 70 else ("#F59E0B" if score >= 50 else "#EF4444")
        return f"<span style='color:{color}; font-size:10px'>{bar}</span>"

    # --- 2. XỬ LÝ DỮ LIỆU HIỂN THỊ (AN TOÀN) ---

    # Cột 1: NGÂN HÀNG
    bank_col = []
    for bank in df['Ngân hàng']:
        bank_col.append(
            f"<span style='font-size:14px; font-weight:bold; color:#0F172A'>{bank}</span><br>"
            f"<span style='font-size:10px; color:#64748B'>VNSTOCK • EQUITY</span>"
        )

    # Cột 2: KHUYẾN NGHỊ
    rec_col = []
    for val in df['Khuyến nghị']:
        val_str = str(val).upper()
        if 'MUA MẠNH' in val_str:
            rec_col.append(f"<b style='color:#059669'>★ MUA MẠNH</b>")
        elif 'MUA' in val_str:
            rec_col.append(f"<b style='color:#10B981'>↗ MUA TÍCH LŨY</b>")
        elif 'NẮM GIỮ' in val_str:
            rec_col.append(f"<span style='color:#3B82F6'>● NẮM GIỮ</span>")
        elif 'TRÁNH' in val_str or 'CẢNH BÁO' in val_str:
            rec_col.append(f"<b style='color:#EF4444'>✕ TRÁNH/BÁN</b>")
        elif 'ĐẦU CƠ' in val_str:
            rec_col.append(f"<b style='color:#F59E0B'>⚠ ĐẦU CƠ</b>")
        else:
            rec_col.append(f"<span style='color:#94A3B8'>-</span>")

    # Cột 3: ROE (Fix lỗi so sánh NaN) - KHÔNG DÙNG HTML
    roe_col = []
    for roe in df['ROE dự kiến (%)']:
        if pd.isna(roe):
            roe_col.append("-")
        else:
            roe = float(roe)
            roe_col.append(f"{roe:.1f}%")

    # Cột 4: RỦI RO (Fix lỗi so sánh NaN) - KHÔNG DÙNG HTML
    risk_col = []
    for risk in df['Điểm Rủi ro']:
        if pd.isna(risk):
            risk_col.append("-")
        else:
            risk = float(risk)
            risk_col.append(f"{risk:.2f}")

    # Cột 5: SỨC KHỎE
    health_col = []
    for score in df['Sức khỏe (0-100)']:
        if pd.isna(score):
            health_col.append("<span style='color:#94A3B8'>-</span>")
        else:
            bar_visual = create_bar(score)
            health_col.append(f"<b>{score:.1f}</b><br>{bar_visual}")

    # --- 3. TẠO MÀNG CHO ROE VÀ RỦI RO ---
    # Tạo mảng màu cho từng cell
    roe_colors = []
    for roe in df['ROE dự kiến (%)']:
        if pd.isna(roe):
            roe_colors.append('#F8FAFC')  # Màu nền nhạt cho N/A
        else:
            roe = float(roe)
            roe_colors.append('#DCFCE7' if roe > 15 else 'white')  # Xanh nhạt nếu >15%

    risk_colors = []
    for risk in df['Điểm Rủi ro']:
        if pd.isna(risk):
            risk_colors.append('#F8FAFC')
        else:
            risk = float(risk)
            risk_colors.append('#FEE2E2' if risk > 5 else 'white')  # Đỏ nhạt nếu >5

    # --- 4. VẼ BẢNG ---
    fig = go.Figure(data=[go.Table(
        columnorder=[1, 2, 3, 4, 5],
        columnwidth=[120, 140, 90, 80, 120],

        header=dict(
            values=[
                "NGÂN HÀNG", "KHUYẾN NGHỊ", "ROE (E)", "RỦI RO", "SỨC KHỎE"
            ],
            line_color='white',
            fill_color='#1E293B',
            align=['left', 'left', 'center', 'center', 'left'],
            font=dict(color='white', size=10, family="Inter"),
            height=35
        ),

        cells=dict(
            values=[bank_col, rec_col, roe_col, risk_col, health_col],
            line_color='#F1F5F9',
            fill_color=['white', 'white', roe_colors, risk_colors, 'white'],  # ✅ MÀU ĐỘNG
            align=['left', 'left', 'center', 'center', 'left'],
            font=dict(
                color=['#1E293B', '#1E293B',
                       ['#166534' if not pd.isna(x) and float(x.replace('%', '')) > 15 else '#334155' for x in roe_col],
                       # ✅ MÀU CHỮ ĐỘNG
                       ['#DC2626' if not pd.isna(x) and x != '-' and float(x) > 5 else '#334155' for x in risk_col],
                       # ✅ MÀU CHỮ ĐỘNG
                       '#1E293B'],
                size=12,
                family="Inter"
            ),
            height=50
        )
    )])

    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        height=min(650, 50 + len(df) * 50),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    return fig