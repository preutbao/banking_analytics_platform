# File: modules/processing.py

import pandas as pd
import numpy as np

def process_financial_ratios(df_raw, duration, begin_date, end_date):
    """
    Xử lý DataFrame financial_ratio thô:
    1. Lọc theo ngày (logic if/else)
    2. Điền giá trị NaN
    3. Đổi tên cột
    (Tương ứng lines 45-92 trong code gốc)
    """
    # 1. Lọc dữ liệu theo ngày
    data = pd.DataFrame() # Tạo DataFrame trống để lưu kết quả
    
    if duration == 'quarterly':
        try:
            # === LOGIC CŨ TỪ CODE THÔ (Đáng tin cậy hơn) ===
            begin_year_numeric = int(begin_date.split('-')[1])
            end_year_numeric = int(end_date.split('-')[1])
            
            # Đảm bảo cột 'year' là numeric để lọc
            df_raw['year'] = pd.to_numeric(df_raw['year'], errors='coerce')
            
            data = df_raw[
                (df_raw['year'] >= begin_year_numeric) & 
                (df_raw['year'] <= end_year_numeric)
            ].copy()
            # === KẾT THÚC LOGIC CŨ ===

        except Exception as e:
            print(f"LỖI (processing.py): Không thể xử lý ngày quý. Lỗi: {e}")
            data = df_raw.copy()

    else: # duration == 'yearly'
        # Người dùng nhập 2018 (begin_date), 2024 (end_date) (kiểu int)
        # df_raw.index là 2018.0 (kiểu float)
        try:
            # Đảm bảo index là numeric để so sánh
            df_raw.index = pd.to_numeric(df_raw.index)
            data = df_raw[(df_raw.index >= begin_date) & (df_raw.index <= end_date)].copy()
        except Exception as e:
            print(f"LỖI (processing.py): Không thể xử lý ngày năm. Lỗi: {e}")
            data = df_raw.copy()

    # 2. Xử lý dữ liệu thiếu (NaN)
    # (Tương ứng lines 68-90 trong code gốc)
    columns_to_process = [
        'priceToEarning', 'priceToBook', 'roe', 'roa', 'earningPerShare', 
        'bookValuePerShare', 'interestMargin', 'nonInterestOnToi', 
        'badDebtPercentage', 'provisionOnBadDebt', 'costOfFinancing', 
        'equityOnTotalAsset', 'equityOnLoan', 'costToIncome', 'equityOnLiability', 
        'epsChange', 'assetOnEquity', 'preProvisionOnToi', 'postTaxOnToi', 
        'loanOnEarnAsset', 'loanOnAsset', 'loanOnDeposit', 'depositOnEarnAsset', 
        'badDebtOnAsset', 'liquidityOnLiability', 'payableOnEquity', 
        'cancelDebt', 'bookValuePerShareChange', 'creditGrowth'
    ]
    
    # === SỬA LỖI: Dùng MEDIAN thay vì MEAN để tránh bị outlier làm méo ===
    for col in columns_to_process:
        if col in data.columns:
            # 1. Chuyển đổi chuỗi
            data.loc[:, col] = data[col].astype(str).str.replace(',', '.', regex=False)
            
            # 2. Ép kiểu số
            data.loc[:, col] = pd.to_numeric(data[col], errors='coerce')
            
            # 3. Loại bỏ outliers TRƯỚC KHI tính median
            # Sử dụng IQR method
            Q1 = data[col].quantile(0.25)
            Q3 = data[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 3 * IQR  # Dùng 3*IQR cho ngưỡng rộng
            upper_bound = Q3 + 3 * IQR
            
            # Đánh dấu outliers là NaN
            data.loc[(data[col] < lower_bound) | (data[col] > upper_bound), col] = np.nan
            
            # 4. Điền NaN bằng MEDIAN (không bị ảnh hưởng bởi outliers)
            median_value = data[col].median()
            data.loc[:, col] = data[col].fillna(median_value)
            
            # 5. (Optional) Thêm giới hạn cứng cho một số chỉ số
            if col == 'priceToEarning':
                data.loc[data[col] > 100, col] = 100  # Giới hạn P/E tối đa 100
            elif col == 'priceToBook':
                data.loc[data[col] > 20, col] = 20  # Giới hạn P/B tối đa 20

    # 3. Đặt lại index và đổi tên cột
    data.reset_index(inplace=True)
    # (Tương ứng lines 91-92 trong code gốc)
    if duration == 'yearly':
        # Đổi tên cột 'index' (ví dụ: 2018.0) thành 'year'
        data.rename(columns={'ticker':'nganhang', 'index':'year'}, inplace=True)
    else: # duration == 'quarterly'
        # Đổi tên cột 'index' (ví dụ: '2018-Q1') thành 'range'
        data.rename(columns={'ticker':'nganhang', 'index':'range'}, inplace=True)
    # --- KẾT THÚC SỬA LỖI ---
    
    return data


def process_balancesheet(cdkt_raw, duration, begin_date, end_date):
    """
    Xử lý DataFrame balancesheet thô:
    1. Tính SIZE và LEV
    2. Áp dụng logic lọc if/elif
    (Tương ứng lines 101-168 trong code gốc)
    """
    cdkt = cdkt_raw.copy() # Làm việc trên bản copy
    
    # 1. Tính toán (chung cho cả 2 trường hợp)
    # (Tương ứng lines 108-113)
    try:
        cdkt['SIZE'] = np.log(cdkt['asset'])
        cdkt['LEV'] = cdkt['debt'] / cdkt['asset']
        # Đổi tên 'congty' thành 'nganhang' ngay từ đầu
        cdkt = cdkt.rename(columns={'congty': 'nganhang'})
        # Giữ lại 'index' (là 'year' hoặc 'range') để lọc
        # cdkt = cdkt[['index', 'SIZE', 'LEV', 'nganhang']] 
    except Exception as e:
        print(f"LỖI (processing.py): Không thể tính SIZE/LEV. Lỗi: {e}")
        return pd.DataFrame() # Trả về df rỗng nếu lỗi

    # 2. Xử lý riêng biệt dựa trên 'duration'
    # (Tương ứng lines 122-168)
    if duration == 'yearly':
        cdkt = cdkt.rename(columns={'index': 'year'})
        cdkt['year'] = cdkt['year'].astype('float')
        # Lọc (begin_date là int, ví dụ: 2018)
        cdkt = cdkt[(cdkt['year'] >= begin_date) & (cdkt['year'] <= end_date)]

    elif duration == 'quarterly':
        cdkt = cdkt.rename(columns={'index': 'range'}) # index đang là 'YYYY-QQ'
        
        # Chuyển đổi ngày để lọc (begin_date là 'Q1-2018')
        try:
            begin_date_converted = f"{begin_date.split('-')[1]}-{begin_date.split('-')[0]}"
            end_date_converted = f"{end_date.split('-')[1]}-{end_date.split('-')[0]}"
            
            # Lọc trên 'range' (đang là 'YYYY-QQ')
            cdkt = cdkt[(cdkt['range'] >= begin_date_converted) & (cdkt['range'] <= end_date_converted)]
        except Exception:
            pass # Bỏ qua lọc nếu lỗi
            
        # Chuyển đổi 'range' từ 'YYYY-QQ' sang 'QQ-YYYY' (để khớp với df 'data')
        cdkt['range'] = cdkt['range'].apply(lambda x: f"{x.split('-')[1]}-{x.split('-')[0]}")
        # Thêm cột 'year' (để gộp với GDP sau này)
        cdkt['year'] = cdkt['range'].apply(lambda x: x.split('-')[1])

    # --- BẮT ĐẦU SỬA (TRẢ VỀ 2 DFs) ---
    # 1. Tạo bản full (để hiển thị)
    cdkt_processed_display = cdkt.copy()

    # 2. Tạo bản model (đã lọc)
    # Xác định các cột cần cho model dựa trên duration
    model_cols = []
    if duration == 'yearly':
        model_cols = ['nganhang', 'year', 'SIZE', 'LEV']
    else: # quarterly
        model_cols = ['nganhang', 'range', 'year', 'SIZE', 'LEV']

    # Lọc ra các cột cần thiết cho model (xử lý lỗi key nếu cột không tồn tại)
    model_cols_exist = [col for col in model_cols if col in cdkt.columns]
    cdkt_processed_model = cdkt[model_cols_exist].copy()

    cdkt_processed_display=cdkt_processed_display.dropna(axis=1, how='all')

    return cdkt_processed_display, cdkt_processed_model
    # --- KẾT THÚC SỬA ---


def process_incomestatement(income_raw, duration, begin_date, end_date):
    """
    Xử lý DataFrame incomestatement thô:
    1. Tính GROWTH
    2. Áp dụng logic lọc if/elif
    (Tương ứng lines 172-228 trong code gốc)
    """
    income = income_raw.copy()
    
    # 1. Tính toán (chung)
    try:
        income['GROWTH'] = income['yearRevenueGrowth']
        income = income.rename(columns={'congty': 'nganhang'})
        # income = income[['index', 'GROWTH', 'nganhang']]
    except Exception as e:
        print(f"LỖI (processing.py): Không thể tính GROWTH. Lỗi: {e}")
        return pd.DataFrame()

    # 2. Xử lý riêng biệt
    if duration == 'yearly':
        income = income.rename(columns={'index': 'year'})
        income['year'] = income['year'].astype('float')
        # Lọc
        income = income[(income['year'] >= begin_date) & (income['year'] <= end_date)]

    elif duration == 'quarterly':
        income = income.rename(columns={'index': 'range'}) # index đang là 'YYYY-QQ'
        
        # Chuyển đổi ngày để lọc
        try:
            begin_date_converted = f"{begin_date.split('-')[1]}-{begin_date.split('-')[0]}"
            end_date_converted = f"{end_date.split('-')[1]}-{end_date.split('-')[0]}"
            # Lọc
            income = income[(income['range'] >= begin_date_converted) & (income['range'] <= end_date_converted)]
        except Exception:
            pass
            
        # Chuyển đổi 'range' từ 'YYYY-QQ' sang 'QQ-YYYY'
        income['range'] = income['range'].apply(lambda x: f"{x.split('-')[1]}-{x.split('-')[0]}")
        # Thêm cột 'year'
        income['year'] = income['range'].apply(lambda x: x.split('-')[1])

    # --- BẮT ĐẦU SỬA (TRẢ VỀ 2 DFs) ---
    # 1. Tạo bản full (để hiển thị)
    income_processed_display = income.copy()

    # 2. Tạo bản model (đã lọc)
    model_cols = []
    if duration == 'yearly':
        model_cols = ['nganhang', 'year', 'GROWTH']
    else: # quarterly
        model_cols = ['nganhang', 'range', 'year', 'GROWTH']

    model_cols_exist = [col for col in model_cols if col in income.columns]
    income_processed_model = income[model_cols_exist].copy()
    income_processed_display=income_processed_display.dropna(axis=1, how='all')
    return income_processed_display, income_processed_model
    # --- KẾT THÚC SỬA ---

def create_final_dataframe(
    data_processed,     # Tham số 1
    cdkt_processed,     # Tham số 2
    income_processed,   # Tham số 3
    age_df,             # Tham số 4 (nhận 'age_df_raw')
    gdp_df,             # Tham số 5 (nhận 'gdp_df_raw')
    duration            # Tham số 6 (nhận 'duration')
):
    """
    Gộp tất cả các DataFrame đã xử lý thành 1 DataFrame cuối cùng.
    (ĐÃ SỬA LỖI LOGIC QUARTERLY - BÁM SÁT CODE THÔ)
    """
    
    # 1. Gộp data và cdkt (Chung)
    join_cols = ['nganhang', 'year'] if duration == 'yearly' else ['nganhang', 'range']
    df_full = pd.merge(data_processed, cdkt_processed, on=join_cols, how='left')

    # 2. Gộp df_full và income (Chung)
    join_cols_income = ['nganhang', 'year'] if duration == 'yearly' else ['nganhang', 'range']
    df_full1 = pd.merge(df_full, income_processed, on=join_cols_income, how='left')

    # 3. Gộp df_full1 và age (Chung)
    df_full2 = pd.merge(df_full1, age_df, on=['nganhang'], how='left')

    # 4. XỬ LÝ NĂM (GDP, AGE) - TÁCH BIỆT LOGIC
    df_full3 = None 
    year_col_to_sort_by = '' # Tên cột năm cuối cùng để sắp xếp

    if duration == 'yearly':
        year_col_to_sort_by = 'year' # Tên cột để dùng
        try:
            # Gộp GDP
            df_full2['year'] = pd.to_numeric(df_full2['year'], errors='coerce').astype(float)
            gdp_df['year'] = pd.to_numeric(gdp_df['year'], errors='coerce').astype(float)
            df_full3 = pd.merge(df_full2, gdp_df, on=['year'], how='left')
        except Exception as e:
            print(f"LỖI (processing.py - yearly): Không thể gộp GDP. Lỗi: {e}")
            df_full3 = df_full2.copy(); df_full3[['GDP', 'IF']] = pd.NA
        
        # Tính AGE
        try:
            df_full3 = df_full3.dropna(subset=['year'])
            df_full3['year'] = df_full3['year'].astype(int)
            df_full3['AGE'] = df_full3['year'] - df_full3['establishedYear'].astype('float') + 1
        except Exception as e:
            print(f"LỖI (processing.py - yearly): Không thể tính AGE. Lỗi: {e}")
            df_full3['AGE'] = pd.NA
    
    else: # duration == 'quarterly'
        # === LOGIC CỦA CODE THÔ BẮT ĐẦU TỪ ĐÂY ===
        year_col_to_sort_by = 'year_x' # <-- SỬ DỤNG 'year_x'
        try:
            # Gộp GDP (Giống code thô, dùng 'year_x')
            # print(df_full2.columns)  # Debug: In các cột hiện có trong df_full2
            df_full2['year'] = pd.to_numeric(df_full2['year'], errors='coerce').astype(float)
            gdp_df['year'] = pd.to_numeric(gdp_df['year'], errors='coerce').astype(float)
            # Gộp 'year_x' với 'year'
            df_full3 = pd.merge(df_full2, gdp_df, on=['year'],how='left')
            # Xóa cột 'year' (từ gdp_df), giữ lại 'year_x'
            # df_full3 = df_full3.drop(columns=['year']) 
        except Exception as e:
            print(f"LỖI (processing.py - quarterly): Không thể gộp GDP. Lỗi: {e}")
            df_full3 = df_full2.copy(); df_full3[['GDP', 'IF']] = pd.NA
        
        # Tính AGE (Giống code thô, dùng 'year_x')
        try:
            df_full3 = df_full3.dropna(subset=['year_x'])
            df_full3['year_x'] = df_full3['year_x'].astype(int)
            df_full3['AGE'] = df_full3['year_x'] - df_full3['establishedYear'].astype('float') + 1
        except Exception as e:
            print(f"LỖI (processing.py - quarterly): Không thể tính AGE. Lỗi: {e}")
            df_full3['AGE'] = pd.NA
        
        # === KHÔNG ĐỔI TÊN (NO RENAME) ===
        # Giữ nguyên 'year_x'
        # === KẾT THÚC LOGIC CODE THÔ ===

    # 6. Tính Tobin's Q (Chung)
    try:
        df_full3['priceToBook'] = pd.to_numeric(df_full3['priceToBook'], errors='coerce')
        df_full3['equityOnTotalAsset'] = pd.to_numeric(df_full3['equityOnTotalAsset'], errors='coerce')
        
        # Tính toán Tobin's Q theo công thức xấp xỉ chính xác
        df_full3['Tobin_Q'] = (df_full3['priceToBook'] * df_full3['equityOnTotalAsset']) + (1 - df_full3['equityOnTotalAsset'])
    except Exception as e:
        print(f"LỖI (processing.py): Không thể tính Tobin_Q. Lỗi: {e}")
        df_full3['Tobin_Q'] = pd.NA

        
    # Dòng code 284 (đã được sửa)
    # Sắp xếp theo cột 'year' (cho yearly) hoặc 'year_x' (cho quarterly)
    df_final = df_full3.sort_values(by=year_col_to_sort_by).copy()
    
    return df_final

def process_cashflow_for_dashboard(tiente_raw, duration, begin_date, end_date):
    """
    Xử lý riêng file cashflow để hiển thị trên dashboard.
    (Tương ứng lines 231-278 trong code gốc)
    """
    tiente = tiente_raw.copy()
    tiente = tiente.rename(columns={'congty': 'nganhang'})

    if duration == 'yearly':
        tiente = tiente.rename(columns={'index': 'year'})
        tiente['year'] = tiente['year'].astype('float')
        tiente = tiente[(tiente['year'] >= begin_date) & (tiente['year'] <= end_date)]

    elif duration == 'quarterly':
        tiente = tiente.rename(columns={'index': 'range'}) # 'YYYY-QQ'
        try:
            begin_date_converted = f"{begin_date.split('-')[1]}-{begin_date.split('-')[0]}"
            end_date_converted = f"{end_date.split('-')[1]}-{end_date.split('-')[0]}"
            tiente = tiente[(tiente['range'] >= begin_date_converted) & (tiente['range'] <= end_date_converted)]
        except Exception:
            pass
        # Đổi sang 'QQ-YYYY' để hiển thị
        tiente['range'] = tiente['range'].apply(lambda x: f"{x.split('-')[1]}-{x.split('-')[0]}")
        tiente['year'] = tiente['range'].apply(lambda x: x.split('-')[1])

    return tiente