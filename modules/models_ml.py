# File: modules/models_ml.py

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
import statsmodels.api as sm
from xgboost import XGBRegressor

def _prepare_ml_data(df_sach, duration):
    """
    Chuẩn bị dữ liệu từ df_sach cho mô hình ML.
    (Tương ứng lines 642-666 trong code gốc)
    """
    Y_col = 'Tobin_Q'
    X_cols = ['roa', 'costToIncome', 'loanOnDeposit', 'SIZE', 'LEV', 'GROWTH', 'AGE', 'GDP', 'IF']
    all_cols = [Y_col] + X_cols
    id_col = 'nganhang'

    # Xác định cột thời gian
    if duration == 'yearly':
        time_col = 'year'
    elif duration == 'quarterly':
        time_col = 'time_numeric' # Cột này đã được tạo trong run_modified_wald_test
    else:
        raise ValueError("Duration không xác định!")

    # Lấy các cột cần thiết
    cols_to_keep = [Y_col] + X_cols + [id_col, time_col]
    
    # df_sach đã được dọn dẹp NaN trong hàm wald_test, nhưng ta kiểm tra lại
    df_ml_data = df_sach[cols_to_keep].copy()
    for col in all_cols:
        df_ml_data[col] = pd.to_numeric(df_ml_data[col], errors='coerce')
    df_ml_data = df_ml_data.dropna(subset=all_cols)
    
    y = df_ml_data[Y_col]
    X = df_ml_data[X_cols]
    time = df_ml_data[time_col]
    
    return X, y, time, X_cols

def _split_data_by_time(X, y, time):
    """
    Chia dữ liệu train/test 80/20 theo thời gian.
    (Tương ứng lines 671-679 trong code gốc)
    """
    split_point = time.quantile(0.8) # Mốc thời gian 80%
    train_mask = (time <= split_point)
    test_mask = (time > split_point)

    X_train, X_test = X[train_mask], X[test_mask]
    y_train, y_test = y[train_mask], y[test_mask]
    
    return X_train, X_test, y_train, y_test, split_point

def _train_rf(X_train, y_train):
    """Huấn luyện mô hình RandomForest."""
    rf_model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    rf_model.fit(X_train, y_train)
    return rf_model

def _train_xgb(X_train, y_train):
    """Huấn luyện mô hình XGBoost."""
    xgb_model = XGBRegressor(n_estimators=100, random_state=42, n_jobs=-1,
                             learning_rate=0.1, max_depth=3)
    xgb_model.fit(X_train, y_train)
    return xgb_model

def _evaluate_ols_on_test(res_ols, X_test, y_test):
    """
    Đánh giá mô hình OLS (đã huấn luyện) trên tập test.
    (Tương ứng lines 699-703 trong code gốc)
    """
    X_test_ols = sm.add_constant(X_test, has_constant='add')
    y_pred_ols = res_ols.predict(X_test_ols)
    rmse_ols = np.sqrt(mean_squared_error(y_test, y_pred_ols))
    return rmse_ols

def _get_rf_importance(rf_model, X_cols):
    """
    Lấy mức độ quan trọng của biến từ RandomForest.
    (Tương ứng lines 712-718 trong code gốc)
    """
    importances = rf_model.feature_importances_
    importance_df = pd.DataFrame({
        'Feature': X_cols,
        'Importance': importances
    }).sort_values(by='Importance', ascending=False)
    return importance_df

def run_ml_comparison(df_sach, res_ols, duration):
    """
    Hàm chính điều phối toàn bộ quy trình ML:
    1. Chuẩn bị dữ liệu
    2. Chia tập Train/Test
    3. Huấn luyện RF, XGB
    4. Đánh giá (RMSE) của RF, XGB, và OLS trên tập Test
    5. Trả về kết quả
    """
    try:
        # 1. Chuẩn bị và chia dữ liệu
        X, y, time, X_cols = _prepare_ml_data(df_sach, duration)
        X_train, X_test, y_train, y_test, split_point = _split_data_by_time(X, y, time)

        # 2. Huấn luyện ML
        rf_model = _train_rf(X_train, y_train)
        xgb_model = _train_xgb(X_train, y_train)

        # 3. Đánh giá (RMSE)
        y_pred_rf = rf_model.predict(X_test)
        rmse_rf = np.sqrt(mean_squared_error(y_test, y_pred_rf))
        
        y_pred_xgb = xgb_model.predict(X_test)
        rmse_xgb = np.sqrt(mean_squared_error(y_test, y_pred_xgb))
        
        # 4. Đánh giá OLS trên cùng tập test
        rmse_ols = _evaluate_ols_on_test(res_ols, X_test, y_test)
        
        # 5. Lấy Feature Importance
        importance_df = _get_rf_importance(rf_model, X_cols)
        
        # 6. Trả về kết quả
        results = {
            'rmse_rf': rmse_rf,
            'rmse_xgb': rmse_xgb,
            'rmse_ols': rmse_ols,
            'feature_importance': importance_df,
            'split_point': split_point,
            'train_size': len(y_train),
            'test_size': len(y_test)
        }
        return results
    
    except Exception as e:
        print(f"LỖI (models_ml.py): {e}")
        return None