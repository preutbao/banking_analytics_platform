import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

# Tải biến môi trường từ file .env (chỉ khi chạy local)
load_dotenv() 

def get_api_key():
    """
    Lấy API key một cách an toàn.
    Ưu tiên .env (local), sau đó đến Streamlit Secrets (cloud).
    """
    
    # 1. Ưu tiên kiểm tra .env (local) trước
    # (Vì load_dotenv() đã chạy ở đầu file)
    local_key = os.getenv("OPENAI_API_KEY")
    if local_key:
        return local_key
    
    # 2. Nếu không có key local, thử Streamlit Secrets (cho Cloud)
    try:
        if hasattr(st, 'secrets') and "OPENAI_API_KEY" in st.secrets:
            return st.secrets["OPENAI_API_KEY"]
    except Exception:
        # Bỏ qua lỗi StreamlitSecretNotFoundError nếu xảy ra
        pass

    # 3. Không tìm thấy ở đâu cả
    return None # Hàm get_ai_explanation sẽ xử lý lỗi này

# Dùng cache để không gọi API liên tục nếu input không đổi
@st.cache_data 
def get_ai_explanation(model_name, model_summary_str):
    """
    Gọi API của OpenAI để giải thích kết quả mô hình.
    """
    api_key = get_api_key()
    if not api_key:
        return "LỖI: Không tìm thấy OPENAI_API_KEY. Vui lòng kiểm tra file .env hoặc Streamlit Secrets."

    try:
        client = OpenAI(api_key=api_key)

        # Đây là "Prompt" của bạn, phần quan trọng nhất!
        system_prompt = """
        Bạn là một trợ lý, chuyên gia về kinh tế lượng và tài chính.
        Nhiệm vụ của bạn là giải thích kết quả của một mô hình hồi quy 
        cho sinh viên đại học.
        Hãy giải thích bằng Tiếng Việt, tập trung vào:
        1. Ý nghĩa của R-squared (hoặc R-squared within).
        2. Các biến nào có ý nghĩa thống kê (p-value < 0.05).
        3. Ý nghĩa thực tế của các hệ số có ý nghĩa đó (ví dụ: ROA tăng 1% thì Tobin_Q thay đổi thế nào).
        4. Đưa ra kết luận tổng quan về mô hình.
        """

        human_prompt = f"""
        Đây là kết quả từ mô hình {model_name}. Hãy giải thích nó:

        {model_summary_str}
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini", # Hoặc gpt-4o, gpt-3.5-turbo
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": human_prompt}
            ]
        )
        return response.choices[0].message.content

    except Exception as e:
        return f"Lỗi khi gọi API OpenAI: {e}"
    
@st.cache_data 
def get_bank_overview(bank_full_name):
    """
    Gọi API của OpenAI để lấy tóm tắt tổng quan về ngân hàng.
    """
    api_key = get_api_key()
    if not api_key:
        return "LỖI: Không tìm thấy OPENAI_API_KEY."

    try:
        client = OpenAI(api_key=api_key)

        # Prompt hệ thống mới, yêu cầu tóm tắt
        system_prompt = """
        Bạn là một chuyên gia phân tích tài chính ngân hàng. 
        Nhiệm vụ của bạn là viết một đoạn tóm tắt tổng quan (không quá 2 câu) 
        về một ngân hàng dựa trên tên đầy đủ của nó.
        
        Văn phong phải cực kỳ chuyên nghiệp, ngắn gọn, và súc tích, 
        giống như trong các báo cáo phân tích đầu tư.
        Chỉ tập trung vào quy mô, lịch sử, hoặc thế mạnh cốt lõi.
        
        Ví dụ:
        Input: Ngân hàng TMCP Ngoại thương Việt Nam
        Output: Là một trong những ngân hàng thương mại nhà nước hàng đầu, Vietcombank có lịch sử lâu đời và thế mạnh vượt trội trong lĩnh vực thanh toán quốc tế và dịch vụ thẻ.
        
        Input: Ngân hàng TMCP Kỹ thương Việt Nam
        Output: Techcombank là một trong những ngân hàng TMCP hàng đầu, nổi bật với chiến lược dẫn dắt số hóa và mô hình "zero-fee", tập trung vào tệp khách hàng có thu nhập cao.
        """

        human_prompt = f"""
        Ngân hàng: {bank_full_name}.
        Hãy viết tóm tắt tổng quan.
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini", # Dùng model mini cho tốc độ
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": human_prompt}
            ],
            temperature=0.3, # Giảm nhiệt độ để AI bớt "sáng tạo"
            max_tokens=150
        )
        return response.choices[0].message.content

    except Exception as e:
        return f"Lỗi khi gọi API OpenAI: {e}"