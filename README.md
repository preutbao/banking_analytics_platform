# 🏦 Banking Analytics Platform (BAP) - Hệ Thống Phân Tích & Định Giá Ngân Hàng

![Project Status](https://img.shields.io/badge/Status-Completed-success?style=flat-square&color=10B981)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31-red?style=flat-square&logo=streamlit)
![License](https://img.shields.io/badge/License-Academic-lightgrey?style=flat-square)

> **Đồ án giữa kỳ Môn học: Gói phần mềm ứng dụng trong tài chính 1**
>
> **Nhóm thực hiện:** Nhóm 10
>
> **Ngày hoàn thành:** 19/11/2025

---

## 📖 Tổng Quan Dự Án

**Banking Analytics Platform (BAP)** là giải pháp công nghệ tài chính (Fintech) tích hợp, được thiết kế để tự động hóa quy trình phân tích, đánh giá sức khỏe và định giá các ngân hàng thương mại tại Việt Nam.

Dự án giải quyết bài toán khó trong việc xử lý dữ liệu tài chính phức tạp bằng cách kết hợp ba mũi nhọn công nghệ:
1.  **Kinh tế lượng (Econometrics):** Kiểm định và xây dựng mô hình định giá (Tobin's Q) chuẩn xác.
2.  **Machine Learning:** So sánh và dự báo hiệu suất bằng các thuật toán phi tuyến tính.
3.  **Generative AI:** Tự động hóa việc giải thích số liệu và tư vấn thông qua Chatbot.

---

## 👥 Thành Viên Nhóm

| STT | Họ và Tên | Mã Sinh Viên | Vai trò & Đóng góp chính |
|:---:|:---|:---|:---|
| 1 | **Ngô Cao Nguyên** | K234141661 | **Project Manager & Architect.** Xây dựng luồng xử lý chính (`app.py`), tích hợp hệ thống. |
| 2 | **Phan Đặng Anh Kiệt** | K234141653 | **Data Engineer.** Xử lý ETL, làm sạch dữ liệu (`data_loader.py`, `ai_chatbot.py`). Xây dựng chức năng chỉ số tài chính và chatbot AI. |
| 3 | **Trần Thị Hoài Nhân** | K234141662 | **Layout Specialist.** Xây dựng, sắp xếp layout final cho dự án (`visuals.py`). |
| 4 | **Huỳnh Bảo Nhi** | K234141663 | **AI & ML Engineer.** Huấn luyện mô hình RF/XGBoost (`models_ml.py`). Xây dựng báo cáo khoa học. |
| 5 | **Cao Huỳnh Tuyết Trân** | K234141684 | **Financial Analyst.** Xây dựng bộ chỉ số sức khỏe CAMELS, logic đầu tư (`financial_health.py`, `investment_advisor.py`). |

---

## 🚀 Tính Năng Nổi Bật (Key Modules)

Hệ thống được chia thành các phân hệ chức năng chuyên biệt:

### 1. 📊 Dashboard Quản Trị & KPI (`app.py`, `visuals.py`)
* **Real-time KPI:** Hiển thị các chỉ số trọng yếu (Tobin's Q, ROE, ROA, NIM, CIR) theo thời gian thực.
* **Interactive Charts:** Biểu đồ tương tác đa chiều (Scatter plot, Box plot, Line chart) giúp so sánh hiệu quả hoạt động giữa các ngân hàng.

### 2. 🏥 Đánh Giá Sức Khỏe Tài Chính (`financial_health.py`, `health_report.py`)
Sử dụng hệ thống chấm điểm **CAMELS mở rộng** (thang điểm 100) với trọng số chuyên gia:
* **Vốn (CAR - 20%):** Đánh giá khả năng chịu đựng rủi ro.
* **Tài sản (NPL - 25%):** Đánh giá chất lượng nợ xấu.
* **Thanh khoản (LDR - 15%):** Đánh giá rủi ro thanh khoản.
* **Sinh lời (ROE/ROA - 25%):** Đánh giá hiệu quả kinh doanh.
* **Hiệu quả (CIR - 15%):** Đánh giá năng lực quản lý chi phí.
* *Output:* Biểu đồ Radar, Heatmap so sánh toàn ngành, và Xếp hạng (Ranking).

### 3. 📈 Mô Hình Kinh Tế Lượng (`models_econs.py`)
Tự động hóa quy trình nghiên cứu định lượng trên dữ liệu bảng (Panel Data):
* **Mô hình hóa:** Chạy đồng thời Pooled OLS, Fixed Effects (FEM), Random Effects (REM).
* **Kiểm định tự động:**
    * Hausman Test (Chọn FEM vs REM).
    * Modified Wald Test (Phát hiện phương sai sai số thay đổi).
    * Wooldridge Test (Phát hiện tự tương quan).
* **Tối ưu hóa:** Tự động áp dụng mô hình **FGLS (Feasible Generalized Least Squares)** để khắc phục các khuyết tật mô hình, đảm bảo tính vững của ước lượng.

### 4. 🤖 Machine Learning & Dự Báo (`models_ml.py`)
* Sử dụng **Random Forest** và **XGBoost** để dự báo định giá doanh nghiệp.
* So sánh hiệu suất (RMSE) giữa ML và các mô hình kinh tế lượng truyền thống.
* Phân tích **Feature Importance**: Xác định yếu tố nào ảnh hưởng lớn nhất đến giá trị ngân hàng.

### 5. 🧠 Robo-Advisor & AI Chatbot (`investment_advisor.py`, `ai_chatbot.py`)
* **Investment Matrix:** Phân loại cổ phiếu vào 4 nhóm hành động: *Mua mạnh, Tăng trưởng, Nắm giữ, Tránh*.
* **Portfolio Suggestion:** Đề xuất danh mục đầu tư dựa trên khẩu vị rủi ro (An toàn/Cân bằng/Mạo hiểm).
* **AI Explainability:** Tích hợp GPT-4o-mini để "phiên dịch" các kết quả thống kê phức tạp sang ngôn ngữ tự nhiên dễ hiểu cho nhà đầu tư.

---

## 🛠️ Cài Đặt & Hướng Dẫn Sử Dụng

### Yêu cầu hệ thống
* Python 3.8 trở lên.
* Tài khoản OpenAI (để sử dụng tính năng Chatbot).

### Các bước cài đặt

1.  **Clone dự án:**
    ```bash
    git clone [https://github.com/](https://github.com/)[username]/banking-analytics-platform.git
    cd banking-analytics-platform
    ```

2.  **Cài đặt môi trường ảo (Khuyến nghị):**
    ```bash
    python -m venv venv
    # Windows:
    venv\Scripts\activate
    # Mac/Linux:
    source venv/bin/activate
    ```

3.  **Cài đặt thư viện:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Cấu hình API Key:**
    * Tạo file `.env` tại thư mục gốc.
    * Thêm dòng sau:
        ```env
        OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx
        ```

5.  **Khởi chạy ứng dụng:**
    ```bash
    streamlit run app.py
    ```

---

## 📂 Cấu Trúc Thư Mục Dự Án

```text
BANKING_ANALYTICS/
├── .env                     # Biến môi trường (API Keys)
├── app.py                   # [Main] Giao diện & Luồng điều khiển chính
├── requirements.txt         # Danh sách thư viện phụ thuộc
├── .streamlit/              # Thư mục chứa config mặc định cho Streamlit
│   └── config.toml          # File config nằm TRONG thư mục này
├── modules/                 # Core Logic
│   ├── data_loader.py       # ETL: Tải dữ liệu từ Vnstock & WorldBank
│   ├── processing.py        # Data Cleaning: Xử lý NaNs, Outliers (IQR)
│   ├── financial_health.py  # Tính điểm sức khỏe (Scoring System)
│   ├── health_report.py     # Tạo báo cáo chi tiết & Biểu đồ chuyên sâu
│   ├── models_econs.py      # Mô hình Kinh tế lượng (FGLS, FEM, REM)
│   ├── models_ml.py         # Mô hình Machine Learning (RF, XGBoost)
│   ├── investment_advisor.py# Logic khuyến nghị đầu tư (Risk-Return)
│   ├── visuals.py           # Thư viện vẽ biểu đồ (Plotly)
│   ├── ai_chatbot.py        # Giao diện Chatbot AI
│   └── openai_explainer.py  # Kết nối API OpenAI
└── ...
```

---

## 🔬 Phương Pháp Luận (Methodology)
Dự án áp dụng quy trình xử lý dữ liệu và phân tích khoa học:

* **Data Cleaning (processing.py):** Sử dụng phương pháp bộ lọc IQR để loại bỏ các giá trị ngoại lai (outliers) gây nhiễu mô hình, đồng thời sử dụng Median Imputation cho dữ liệu khuyết thiếu.

* **Feature Engineering:** Tính toán các biến phái sinh như Tobin's Q (Proxy cho định giá), SIZE (Log tài sản), LEV (Đòn bẩy).

* **Econometric Strategy:** Quy trình kiểm định tuần tự: Pooled OLS -> Hausman -> Diagnostic Tests -> FGLS (Mô hình tối ưu cuối cùng).

* **Investment Logic:** Kết hợp giữa Sức khỏe tài chính (Internal Health) và Kỳ vọng thị trường (Tobin's Q) để đưa ra khuyến nghị 3 lớp (3-layer recommendation).

---

## ⚠️ Disclaimer
Sản phẩm được xây dựng nhằm mục đích nghiên cứu học thuật cho môn học Gói phần mềm ứng dụng trong tài chính 1. Các khuyến nghị đầu tư từ hệ thống mang tính chất tham khảo dựa trên dữ liệu lịch sử, không đảm bảo lợi nhuận trong tương lai.

© 2025 Banking Analytics Platform Team. All Rights Reserved.