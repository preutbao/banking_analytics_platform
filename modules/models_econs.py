# File: modules/models_econs.py

import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy.stats import chi2, f
from linearmodels.panel import PanelOLS, RandomEffects, PooledOLS, compare

def _prepare_panel_data(df, y_var, x_vars):
    """
    Chuẩn bị dữ liệu cho linearmodels:
    - Tự động phát hiện Quarterly hay Yearly để set index đúng.
    """
    # 1. Định nghĩa các biến
    all_cols = [y_var] + x_vars
    
    # 2. Xác định cột định danh (nganhang) và cột thời gian (time_col)
    data = df.copy()
    
    if 'range' in data.columns:
        # Xử lý cho dữ liệu QUÝ: Tạo index số (Ví dụ: 2020.25 cho Q2)
        try:
            # Tách chuỗi để lấy Quý và Năm (format 'Q1-2020' hoặc '2020-Q1')
            def convert_quarter_to_num(x):
                parts = str(x).split('-')
                q = 0
                y = 0
                for p in parts:
                    if 'Q' in p: q = int(p.replace('Q', ''))
                    if len(p) == 4 and p.isdigit(): y = int(p)
                # Chuyển thành số thập phân: Q1=.0, Q2=.25, Q3=.50, Q4=.75
                return y + (q - 1) / 4

            data['time_index'] = data['range'].apply(convert_quarter_to_num)
            time_col = 'time_index'
        except:
            # Fallback: Nếu lỗi convert thì dùng index giả lập
            # (Đây là bước quan trọng để tránh crash)
            data['time_index'] = range(len(data)) 
            time_col = 'time_index'
    else:
        # Xử lý cho dữ liệu NĂM
        time_col = 'year'

    # 3. Ép kiểu và xóa NaNs
    cols_to_keep = all_cols + ['nganhang', time_col]
    # Đảm bảo các cột tồn tại
    cols_to_keep = [c for c in cols_to_keep if c in data.columns]
    
    df_clean = data[cols_to_keep].copy()
    
    for col in all_cols:
        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
    
    df_clean = df_clean.dropna(subset=all_cols)

    # 4. Set index cho Panel Data (Entity, Time)
    try:
        df_panel = df_clean.set_index(['nganhang', time_col])
    except Exception:
        # Nếu trùng lặp index, drop duplicates
        df_clean = df_clean.drop_duplicates(subset=['nganhang', time_col])
        df_panel = df_clean.set_index(['nganhang', time_col])
        
    # 5. Định nghĩa y và X
    y = df_panel[y_var]
    X = df_panel[x_vars]
    X = sm.add_constant(X, has_constant='add') 
    
    return y, X, df_panel

def run_pooled_ols(df_processed):
    """
    Chạy mô hình Pooled OLS.
    (Tương ứng lines 375-377 trong code gốc)
    """
    y_var = 'Tobin_Q'
    x_vars = ['roa', 'costToIncome', 'loanOnDeposit', 'SIZE', 'LEV', 'GROWTH', 'AGE', 'GDP', 'IF']
    
    try:
        y, X, _ = _prepare_panel_data(df_processed, y_var, x_vars)
        model = PooledOLS(y, X)
        results = model.fit()
        return results
    except Exception as e:
        return f"Lỗi khi chạy Pooled OLS: {e}"

def run_rem(df_processed):
    """
    Chạy mô hình Random Effects (REM).
    (Tương ứng lines 379-381 trong code gốc)
    """
    y_var = 'Tobin_Q'
    x_vars = ['roa', 'costToIncome', 'loanOnDeposit', 'SIZE', 'LEV', 'GROWTH', 'AGE', 'GDP', 'IF']
    
    try:
        y, X, _ = _prepare_panel_data(df_processed, y_var, x_vars)
        model = RandomEffects(y, X)
        results = model.fit()
        return results
    except Exception as e:
        return f"Lỗi khi chạy REM: {e}"

def run_fem(df_processed):
    """
    Chạy mô hình Fixed Effects (FEM).
    """
    y_var = 'Tobin_Q'
    x_vars = ['roa', 'costToIncome', 'loanOnDeposit', 'SIZE', 'LEV', 'GROWTH', 'AGE', 'GDP', 'IF']
    
    try:
        y, X, _ = _prepare_panel_data(df_processed, y_var, x_vars)
        
        # --- SỬA QUAN TRỌNG: drop_absorbed=True ---
        # Nó sẽ tự động loại bỏ các biến bị cộng tuyến (như GDP nếu trùng năm) thay vì báo lỗi
        model = PanelOLS(y, X, entity_effects=True, drop_absorbed=True) 
        
        results = model.fit()
        return results
    except Exception as e:
        return f"Lỗi khi chạy FEM: {e}"

def run_model_comparison(pooled_res, fem_res, rem_res):
    """
    So sánh 3 mô hình.
    (Tương ứng line 389 trong code gốc)
    """
    try:
        comparison = compare({"Pooled_OLS": pooled_res, "FEM": fem_res, "REM": rem_res})
        return comparison
    except Exception as e:
        return f"Lỗi khi so sánh mô hình: {e}"

def hausman_old_logic(fe, re):
    """
    Hàm kiểm định Hausman với logic p-value / 2.
    (Lấy 100% từ code gốc lines 397-432)
    """
    common_params = set(fe.params.index) & set(re.params.index)
    common_params = sorted(common_params)

    diff = fe.params[common_params] - re.params[common_params]
    cov_fe = fe.cov.loc[common_params, common_params]
    cov_re = re.cov.loc[common_params, common_params]
    cov_diff = cov_fe - cov_re

    try:
        inv_cov_diff = np.linalg.pinv(cov_diff)
    except np.linalg.LinAlgError:
        print("Lỗi: Không thể nghịch đảo ma trận hiệp phương sai.")
        return np.nan, 0, np.nan

    stat = round(diff.T @ inv_cov_diff @ diff, 2)
    df = len(diff)
    p_value = (chi2.sf(stat, df)) / 2  # Logic cũ

    return stat, df, p_value

def _xttest3(data, group_col, residual_col):
    """
    Hàm tính toán cốt lõi của Modified Wald Test.
    (Lấy 100% từ code gốc lines 435-459)
    """
    sigma_i_sq = data.groupby(group_col)[residual_col].apply(lambda x: np.mean(x**2))
    Ti = data.groupby(group_col).size()
    sigma_sq = np.mean(data[residual_col]**2)

    def calc_vi(x):
        T = len(x)
        if T < 2: # Thêm kiểm tra để tránh lỗi T-1 = 0
            return np.nan
        sigma_i = np.mean(x**2)
        vi = (1/(T*(T-1))) * np.sum((x**2 - sigma_i)**2)
        return vi

    Vi = data.groupby(group_col)[residual_col].apply(calc_vi).dropna()
    
    # Chỉ tính W trên các nhóm hợp lệ (đã tính được Vi)
    valid_groups = Vi.index
    sigma_i_sq_valid = sigma_i_sq[valid_groups]
    
    W = np.sum(((sigma_i_sq_valid - sigma_sq)**2) / Vi)
    df = len(sigma_i_sq_valid)
    p_value = chi2.sf(W, df)

    return W, df, p_value

def run_modified_wald_test(df_full3, duration):
    """
    Chạy kiểm định Modified Wald Test (xttest3).
    Bao gồm logic chuẩn bị dữ liệu (tạo 'df_sach', chạy OLS, lấy residuals).
    (Tương ứng lines 461-526 trong code gốc)
    """
    
    # 1. Tạo df_sach (xóa trùng lặp)
    df_sach = pd.DataFrame()
    if duration == 'quarterly':
        parts = df_full3['range'].str.split('-')
        year = parts.str[1]
        quarter = parts.str[0]
        map_quy = {'Q1': '.1', 'Q2': '.2', 'Q3': '.3', 'Q4': '.4'}
        quarter_str = quarter.map(map_quy)
        df_full3['time_numeric'] = (year + quarter_str).astype(float)

        df_sach = df_full3.drop_duplicates(subset=['nganhang', 'time_numeric'])

    elif duration == 'yearly':
        df_sach = df_full3.drop_duplicates(subset=['nganhang', 'year'])

    # 2. Chuẩn bị dữ liệu cho OLS
    Y_col = 'Tobin_Q'
    X_cols = ['roa', 'costToIncome', 'loanOnDeposit', 'SIZE', 'LEV', 'GROWTH', 'AGE', 'GDP', 'IF']
    all_cols = [Y_col] + X_cols
    
    df_numeric = df_sach[all_cols].copy()
    for col in all_cols:
        df_numeric[col] = pd.to_numeric(df_numeric[col], errors='coerce')

    df_numeric_clean = df_numeric.join(df_sach['nganhang'])
    df_numeric_clean = df_numeric_clean.dropna()

    Y_clean = df_numeric_clean[Y_col]
    X_clean = df_numeric_clean[X_cols]
    X_clean = sm.add_constant(X_clean) 

    # 3. Chạy OLS để lấy residuals
    model_ols = sm.OLS(Y_clean, X_clean)
    res_ols = model_ols.fit() 

    # 4. Lấy phần dư
    df_ket_qua = df_numeric_clean.copy()
    df_ket_qua['residuals'] = res_ols.resid

    # 5. Chạy xttest3
    W, df, p_val = _xttest3(df_ket_qua, 'nganhang', 'residuals')
    
    # 6. Lấy kết quả OLS với sai số robust (để hiển thị)
    try:
        res_ols_robust = res_ols.get_robustcov_results(cov_type='HC1')
    except Exception:
        res_ols_robust = res_ols.get_robustcov_results(cov_type='HC0')
        
    return W, df, p_val, res_ols_robust, df_sach # Trả về df_sach cho ML

def wooldridge_test(df, id_col, time_col, dep_var, indep_vars):
    """
    Hàm kiểm định tự tương quan Wooldridge.
    (Lấy 100% từ code gốc lines 530-581)
    """
    # Hàm này đã bao gồm reset_index, nên không cần df_panel
    df = df.copy()
    if not isinstance(df.index, pd.MultiIndex):
        print("Wooldridge: Cần df_panel với MultiIndex.")
        # Nếu không phải, thử tạo lại
        try:
            df = df.set_index([id_col, time_col])
        except Exception:
             # Nếu thất bại, dùng reset_index (như code gốc)
             df.reset_index(inplace=True)
    else:
        df.reset_index(inplace=True)


    df[id_col] = df[id_col].astype('category')
    df[time_col] = pd.to_numeric(df[time_col], errors='coerce')

    numeric_cols = indep_vars + [dep_var]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    df.dropna(subset=[id_col, time_col] + numeric_cols, inplace=True)
    df_sorted = df.sort_values(by=[id_col, time_col])
    
    # Kiểm tra nếu còn dữ liệu sau khi dropna
    if df_sorted.empty:
        return np.nan, np.nan, "Không đủ dữ liệu sau khi dọn dẹp (Wooldridge)"
        
    df_diff = df_sorted.groupby(id_col)[numeric_cols].diff().dropna()
    
    if df_diff.empty:
        return np.nan, np.nan, "Không đủ dữ liệu cho sai phân (Wooldridge)"

    formula = f"{dep_var} ~ {' + '.join(indep_vars)}"
    model_fd = smf.ols(formula=formula, data=df_diff).fit()

    df_diff['residual_fd'] = model_fd.resid
    df_diff[id_col] = df_sorted.loc[df_diff.index, id_col]
    df_diff['residual_fd_lag'] = df_diff.groupby(id_col)['residual_fd'].shift(1)
    df_diff_lag = df_diff.dropna(subset=['residual_fd_lag'])
    
    if df_diff_lag.empty:
        return np.nan, np.nan, "Không đủ dữ liệu cho kiểm định (Wooldridge)"

    X = sm.add_constant(df_diff_lag['residual_fd_lag'])
    y = df_diff_lag['residual_fd']
    clusters = df_diff_lag[id_col]

    model_test = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': clusters})
    coef_lag = model_test.params['residual_fd_lag']
    se_lag = model_test.bse['residual_fd_lag']
    t_stat = (coef_lag + 0.5) / se_lag
    df_denom = clusters.nunique() - 1
    
    if df_denom <= 0:
        return np.nan, np.nan, "Không đủ số cụm (clusters) (Wooldridge)"

    F_stat = t_stat ** 2
    p_value = f.sf(F_stat, 1, df_denom)

    return F_stat, p_value, f"F(1, {df_denom}) = {F_stat:.3f}"

def run_fgls_model(df_processed):
    """
    Chạy mô hình FGLS (Feasible Generalized Least Squares).
    """
    y_var = 'Tobin_Q'
    x_vars = ['roa', 'costToIncome', 'loanOnDeposit', 'SIZE', 'LEV', 'GROWTH', 'AGE', 'GDP', 'IF']
    
    try:
        # 1. Sử dụng hàm prepare mới để lấy dữ liệu sạch và đúng index
        y, X, df_panel = _prepare_panel_data(df_processed, y_var, x_vars)
        
        # 2. Chạy OLS để lấy residuals
        ols_model = sm.OLS(y.values, X.values)
        ols_res = ols_model.fit()
        
        # 3. Tính log(resid^2)
        resid_sq = ols_res.resid ** 2
        log_resid_sq = np.log(resid_sq)
        
        # 4. Hồi quy phụ để ước lượng phương sai
        var_model = sm.OLS(log_resid_sq, X.values).fit()
        fitted_var = np.exp(var_model.fittedvalues)
        
        # 5. Chạy WLS (FGLS) với trọng số
        weights = 1.0 / fitted_var
        fgls_model = sm.WLS(y.values, X.values, weights=weights)
        fgls_results = fgls_model.fit()
        
        # Gán tên biến để hiển thị đẹp
        fgls_results.model.data.xnames = ['const'] + x_vars
        
        return fgls_results
        
    except Exception as e:
        return f"Lỗi khi chạy FGLS: {e}"