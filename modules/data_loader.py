# File: modules/data_loader.py

import streamlit as st
import pandas as pd
from vnstock import (
    listing_companies, 
    financial_ratio, 
    financial_flow, 
    company_overview
)
# from pandas_datareader import wb
import requests

# --- 1. Tải danh sách công ty (Cache 1 lần mỗi ngày) ---
@st.cache_data(ttl="1d")
def load_listing_companies():
    """Tải danh sách tất cả công ty niêm yết từ vnstock."""
    return listing_companies()

# --- 2. Tải các chỉ số tài chính (KPIs) ---
@st.cache_data
def load_financial_ratios(tickers, duration):
    """
    Tải financial_ratio cho danh sách tickers và duration cụ thể.
    (Lấy từ code gốc, vòng lặp lines 37-43) [cite: 1]
    """
    df = pd.DataFrame()
    for i in tickers:
        try:
            x = financial_ratio(i, duration, True).T
            df = pd.concat([df, x])
        except Exception:
            continue
    return df

# --- 3. Tải dữ liệu Bảng Cân Đối Kế Toán ---
@st.cache_data
def load_balancesheet_data(tickers, duration):
    """
    Tải financial_flow (balancesheet) để tính SIZE, LEV.
    (Lấy từ code gốc, vòng lặp lines 101-110) [cite: 1]
    """
    cdkt = pd.DataFrame()
    for i in tickers:
        try:
            x = financial_flow(symbol=i, report_type='balancesheet', report_range=duration)
            dx = x.copy() # Lấy tất cả các cột
            dx['congty'] = i
            cdkt = pd.concat([cdkt, dx])
        except Exception as e:
            print(f"Lỗi (balancesheet) mã {i}: {e}")
            continue
    cdkt = cdkt.reset_index()
    return cdkt

# --- 4. Tải dữ liệu Báo Cáo KQKD ---
@st.cache_data
def load_incomestatement_data(tickers, duration):
    """
    Tải financial_flow (incomestatement) để tính GROWTH.
    (Lấy từ code gốc, vòng lặp lines 172-178) [cite: 17, 18]
    """
    income = pd.DataFrame()
    for i in tickers:
        try:
            y = financial_flow(symbol=i, report_type='incomestatement', report_range=duration)
            dy = y.copy() # Lấy tất cả các cột
            dy['congty'] = i
            income = pd.concat([income, dy])
        except Exception as e:
            print(f"Lỗi (income) mã {i}: {e}")
            continue
    income = income.reset_index()
    return income

# --- 5. Tải dữ liệu Thông tin Công ty ---
@st.cache_data
def load_company_overviews(tickers):
    """
    Tải company_overview để lấy 'establishedYear' (tính AGE).
    (Lấy từ code gốc, vòng lặp lines 290-293) [cite: 1]
    """
    df_list = []
    for i in tickers:
        try:
            x = company_overview(i)
            df_list.append(x)
        except Exception:
            continue
    
    age_df = pd.concat(df_list)
    age_df = age_df.rename(columns={'ticker':'nganhang'})
    return age_df[['establishedYear','nganhang']]

# --- 6. Tải dữ liệu Vĩ mô (GDP, IF) ---
@st.cache_data
def load_macro_data2(start_year, end_year):  #tạm tắt hàm này do dữ liệu tải về từ pandas_datareader bị lỗi
    """
    Tải dữ liệu GDP (tăng trưởng) và IF (lạm phát) từ World Bank
    bằng cách gọi API trực tiếp (thay thế cho pandas_datareader).
    """
    
    # Giữ nguyên logic xử lý end_year từ code gốc
    if end_year > 2024:
        end_year = 2024
    
    # Định nghĩa các chỉ số và tên cột mong muốn
    indicators_map = {
        'NY.GDP.MKTP.KD.ZG': 'GDP',  # Tăng trưởng GDP
        'FP.CPI.TOTL.ZG': 'IF'      # Lạm phát (CPI)
    }
    indicators_str = ';'.join(indicators_map.keys())
    country_code = 'VNM'

    # Xây dựng URL và tham số cho API
    base_url = f"http://api.worldbank.org/v2/country/{country_code}/indicator/{indicators_str}"
    params = {
        'date': f"{start_year}:{end_year}",
        'format': 'json',
        'per_page': 1000  # Đảm bảo lấy đủ dữ liệu
    }

    try:
        # Gọi API
        response = requests.get(base_url, params=params)
        response.raise_for_status()  # Báo lỗi nếu request thất bại
        data = response.json()

        # Kiểm tra dữ liệu trả về (dữ liệu chính nằm ở index 1)
        if not data or len(data) < 2 or not data[1]:
            st.warning(f"Không tìm thấy dữ liệu vĩ mô cho giai đoạn {start_year}-{end_year}.")
            # Trả về DataFrame rỗng với đúng cấu trúc cột
            return pd.DataFrame(columns=['year', 'GDP', 'IF']).set_index(
                pd.Index([], name='country')
            )

        # Xử lý dữ liệu JSON
        raw_data = data[1]
        processed_data = []
        for item in raw_data:
            if item['value'] is not None:
                processed_data.append({
                    'country': item['country']['value'],
                    'year': item['date'],
                    'indicator_name': indicators_map[item['indicator']['id']],
                    'value': item['value']
                })

        if not processed_data:
            st.warning(f"Không có dữ liệu (non-null) nào trong giai đoạn {start_year}-{end_year}.")
            return pd.DataFrame(columns=['year', 'GDP', 'IF']).set_index(
                pd.Index([], name='country')
            )

        # Chuyển đổi thành DataFrame
        df = pd.DataFrame(processed_data)

        # --- Tái tạo định dạng y hệt code gốc ---
        
        # 1. Dùng pivot_table để tạo MultiIndex (country, year)
        #    và các cột 'GDP', 'IF'
        gdp_if_df = df.pivot_table(
            index=['country', 'year'], 
            columns='indicator_name', 
            values='value'
        )
        
        # Đổi tên trục cột (giống hệt output của wb.download)
        gdp_if_df = gdp_if_df.rename_axis(columns=None)

        # 2. Đổi tên cột (đã được thực hiện bởi pivot_table)
        # Đảm bảo đúng thứ tự cột nếu cần
        gdp_if_df = gdp_if_df.reindex(columns=['GDP', 'IF'])

        # 3. Reset index 'year' (giống hệt code gốc)
        gdp_if_df = gdp_if_df.reset_index(level='year')
        
        # 4. Chuyển 'year' sang float (giống hệt code gốc)
        gdp_if_df['year'] = gdp_if_df['year'].astype('float')

        return gdp_if_df

    except requests.exceptions.RequestException as e:
        st.error(f"Lỗi khi gọi API World Bank: {e}")
        return pd.DataFrame(columns=['year', 'GDP', 'IF']).set_index(
            pd.Index([], name='country')
        )
    except Exception as e:
        st.error(f"Lỗi khi xử lý dữ liệu: {e}")
        return pd.DataFrame(columns=['year', 'GDP', 'IF']).set_index(
            pd.Index([], name='country')
        )

import pandas as pd
import streamlit as st

# --- 6. Tải dữ liệu Vĩ mô (GDP, IF) ---
@st.cache_data
def load_macro_data(start_year, end_year):
    """
    Tải dữ liệu Vĩ mô (GDP, IF) - Phiên bản GÁN CỨNG (Hardcoded)
    Sửa lỗi: Trả về 'year' dưới dạng SỐ NGUYÊN (int) để khớp với mô hình FGLS.
    """
    
    # 1. Định nghĩa dữ liệu thô
    #    QUAN TRỌNG: 'year' là số nguyên (int), không phải float (2018.0)
    data = {
        'year': [
            2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014,
            2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024
        ],
        'GDP': [
            7.547248, 6.979955, 7.129504, 5.661771, 6.597898, 6.423245, 6.240865, 5.253316, 5.553511, 6.000000,
            6.682009, 6.490000, 7.045007, 6.900000, 6.853693, 2.853316, 2.853316, 5.553511, 6.682009, 7.069187
        ],
        'IF': [
            8.284572, 7.418017, 8.044101, 23.115488, 9.716968, 6.277483, 6.169103, 5.594763, 6.092075, 4.854554,
            2.668842, 4.694694, 3.592236, 3.220934, 3.220934, 1.920916, 3.220934, 3.220934, 3.621893, 3.621893
        ]
    }

    
    # 2. Tạo DataFrame
    # Cột 'year' bây giờ sẽ tự động có kiểu int64
    gdp_df = pd.DataFrame(data)
    
    # 3. Tạo định dạng y hệt code gốc
    gdp_df['country'] = 'Viet Nam'
    gdp_df = gdp_df.set_index('country')
    
    # 4. Lọc dữ liệu dựa trên đầu vào
    mask = (gdp_df['year'] >= start_year) & (gdp_df['year'] <= end_year)
    
    # Dùng .copy() để đảm bảo DataFrame mới được tạo, tránh lỗi
    gdp_df = gdp_df[mask].copy()

    return gdp_df

# --- 7. Tải dữ liệu Lưu chuyển tiền tệ (Cho Dashboard) ---
@st.cache_data
def load_cashflow_data(tickers, duration):
    """
    Tải financial_flow (cashflow) để hiển thị trên dashboard.
    (Lấy từ code gốc, vòng lặp lines 222-228) [cite: 24, 25]
    """
    tiente = pd.DataFrame()
    for i in tickers:
        try:
            z = financial_flow(symbol=i, report_type='cashflow', report_range=duration)
            z['congty'] = i # Giữ lại mã công ty
            tiente = pd.concat([tiente, z])
        except Exception as e:
            print(f"Lỗi (cashflow) mã {i}: {e}")
            continue
    tiente = tiente.reset_index()
    return tiente