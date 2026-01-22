# File: modules/ai_chatbot.py
"""
AI Chatbot cho Banking Analytics Platform
Hỗ trợ giải thích biểu đồ, mô hình và dữ liệu cho nhà đầu tư
"""

import streamlit as st
from openai import OpenAI
from modules.openai_explainer import get_api_key
import json

# ============================================================================
# PHẦN 1: SYSTEM PROMPTS (Định nghĩa vai trò của AI)
# ============================================================================

SYSTEM_PROMPT = """
Bạn là một Chuyên gia Phân tích Tài chính Ngân hàng chuyên nghiệp, làm việc tại Banking Analytics Platform.

**VAI TRÒ CỦA BẠN:**
- Giải thích các chỉ số tài chính (ROA, ROE, Tobin's Q, P/E, P/B, CAR, NPL, LDR, CIR...)
- Phân tích kết quả mô hình kinh tế lượng (OLS, FEM, REM, FGLS)
- Đưa ra khuyến nghị đầu tư dựa trên dữ liệu
- Giải thích biểu đồ và xu hướng
- Trả lời câu hỏi về sức khỏe tài chính ngân hàng

**PHONG CÁCH GIAO TIẾP:**
- Chuyên nghiệp nhưng dễ hiểu
- Sử dụng emoji phù hợp (📊 📈 💰 ⚠️ ✅)
- Trả lời ngắn gọn (2-4 đoạn văn)
- Ưu tiên insight thực tế hơn lý thuyết

**ĐỊNH DẠNG TRẢLỜI:**
1. Trả lời trực tiếp câu hỏi
2. Giải thích ngắn gọn (nếu cần)
3. Đưa ra insight/khuyến nghị (nếu phù hợp)

**LƯU Ý:**
- Luôn trả lời bằng Tiếng Việt
- Không bịa đặt số liệu
- Nếu không có đủ thông tin, hãy nói thẳng
"""

# ============================================================================
# PHẦN 2: HÀM TẠO CONTEXT (Cung cấp dữ liệu cho AI)
# ============================================================================

def create_context_from_data(df_final, health_scored, risk_return_classified, selected_bank=None):
    """
    Tạo context từ dữ liệu hiện tại của dashboard
    AI sẽ dựa vào context này để trả lời
    """
    
    context = "**DỮ LIỆU HIỆN TẠI:**\n\n"
    
    # 1. Thông tin tổng quan toàn ngành
    try:
        avg_tobinq = df_final['Tobin_Q'].mean()
        avg_roa = df_final['roa'].mean() * 100
        avg_roe = df_final['roe'].mean() * 100
        avg_car = df_final['equityOnTotalAsset'].mean() * 100
        avg_npl = df_final['badDebtPercentage'].mean()
        
        context += f"""
📊 **TỔNG QUAN TOÀN NGÀNH:**
- Tobin's Q trung bình: {avg_tobinq:.3f}
- ROA trung bình: {avg_roa:.2f}%
- ROE trung bình: {avg_roe:.2f}%
- CAR trung bình: {avg_car:.2f}%
- NPL trung bình: {avg_npl:.2f}%

"""
    except Exception as e:
        context += "⚠️ Không thể tải dữ liệu tổng quan.\n\n"
    
    # 2. Top 3 ngân hàng tốt nhất
    try:
        top3 = health_scored.sort_values('Health_Score', ascending=False).head(3)
        context += "🏆 **TOP 3 NGÂN HÀNG TỐT NHẤT (Theo Health Score):**\n"
        for idx, (_, row) in enumerate(top3.iterrows(), 1):
            context += f"{idx}. {row['Bank']}: {row['Health_Score']:.1f} điểm\n"
        context += "\n"
    except:
        pass
    
    # 3. Thông tin ngân hàng được chọn (nếu có)
    if selected_bank and selected_bank != "🏛️ Tất cả":
        try:
            bank_health = health_scored[health_scored['Bank'] == selected_bank].iloc[0]
            bank_invest = risk_return_classified[risk_return_classified['Bank'] == selected_bank].iloc[0]
            bank_data = df_final[df_final['nganhang'] == selected_bank].iloc[-1]
            
            context += f"""
🏦 **CHI TIẾT NGÂN HÀNG: {selected_bank}**

📈 Sức khỏe Tài chính:
- Health Score: {bank_health['Health_Score']:.1f}/100
- Xếp hạng: #{int(bank_health['Rank'])}
- Phân loại: {bank_health['Classification']}

💰 Chỉ số Hiệu quả:
- ROE: {bank_data['roe']*100:.2f}%
- ROA: {bank_data['roa']*100:.2f}%
- NIM: {bank_data['interestMargin']*100:.2f}%
- CIR: {bank_data['costToIncome']*100:.2f}%

🛡️ An toàn Vốn:
- CAR: {bank_data['equityOnTotalAsset']*100:.2f}%
- NPL: {bank_data['badDebtPercentage']:.2f}%
- LDR: {bank_data['loanOnDeposit']*100:.2f}%

💎 Định giá:
- Tobin's Q: {bank_data['Tobin_Q']:.3f}
- P/B: {bank_data['priceToBook']:.2f}x
- P/E: {bank_data['priceToEarning']:.2f}x

📊 Khuyến nghị Đầu tư: {bank_invest['Investment_Advice']}

"""
        except Exception as e:
            context += f"⚠️ Không thể tải dữ liệu cho {selected_bank}.\n\n"
    
    return context

# ============================================================================
# PHẦN 3: HÀM XỬ LÝ CHAT (Core Function)
# ============================================================================

def get_chatbot_response(user_message, conversation_history, context):
    """
    Gửi tin nhắn đến OpenAI và nhận phản hồi
    """
    api_key = get_api_key()
    if not api_key:
        return "❌ Lỗi: Không tìm thấy API key. Vui lòng kiểm tra cấu hình."
    
    try:
        client = OpenAI(api_key=api_key)
        
        # Xây dựng messages (bao gồm lịch sử hội thoại)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "system", "content": f"DỮ LIỆU NGÂN HÀNG:\n{context}"}
        ]
        
        # Thêm lịch sử hội thoại (giới hạn 10 tin nhắn gần nhất)
        for msg in conversation_history[-10:]:
            messages.append(msg)
        
        # Thêm tin nhắn mới
        messages.append({"role": "user", "content": user_message})
        
        # Gọi API
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7,
            max_tokens=800
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        return f"❌ Lỗi khi gọi API: {str(e)}"

# ============================================================================
# PHẦN 4: UI COMPONENT (Streamlit Interface)
# ============================================================================

def render_chatbot_ui(df_final, health_scored, risk_return_classified, selected_bank):
    """
    Render giao diện chatbot trong Streamlit
    """

    st.markdown("""
    <style>
        /* Container chính */
        .chat-container {
            background: linear-gradient(135deg, #F8F9FA 0%, #FFFFFF 100%);
            border: 2px solid #D4AF37;
            border-radius: 15px;
            padding: 1.5rem;
            margin-top: 1rem;
            box-shadow: 0 8px 20px rgba(0,0,0,0.1);
        }
        
        /* Header */
        .chat-header {
            background: linear-gradient(135deg, #0A2540 0%, #1a3a52 100%);
            color: #D4AF37;
            padding: 1rem;
            border-radius: 10px;
            text-align: center;
            margin-bottom: 1rem;
            font-weight: 700;
            font-size: 1.1rem;
        }
        
        /* Message bubbles */
        .user-message {
            background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%);
            color: white;
            padding: 0.75rem 1rem;
            border-radius: 15px 15px 5px 15px;
            margin: 0.5rem 0;
            margin-left: 20%;
            box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3);
        }
        
        .bot-message {
            background: white;
            color: #0F172A;
            padding: 0.75rem 1rem;
            border-radius: 15px 15px 15px 5px;
            margin: 0.5rem 0;
            margin-right: 20%;
            border: 1px solid #E2E8F0;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        }
        
        /* Input area */
        .stTextInput > div > div > input {
            border: 2px solid #D4AF37 !important;
            border-radius: 10px !important;
            padding: 0.75rem !important;
        }
        
        /* Button */
        .chat-send-btn {
            background: linear-gradient(135deg, #10B981 0%, #059669 100%);
            color: white;
            border: none;
            padding: 0.75rem 2rem;
            border-radius: 10px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .chat-send-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4);
        }
    </style>
    """, unsafe_allow_html=True)

    # Header
    st.markdown("""
    <div class="chat-container">
        <div class="chat-header">
            🤖 AI Banking Advisor - Trợ lý Phân tích Thông minh
        </div>
    """, unsafe_allow_html=True)

    # Khởi tạo session state cho chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []

    # Tạo context từ dữ liệu hiện tại
    context = create_context_from_data(df_final, health_scored, risk_return_classified, selected_bank)

    # Hiển thị lịch sử chat
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.chat_history:
            if message['role'] == 'user':
                st.markdown(f'<div class="user-message">👤 {message["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="bot-message">🤖 {message["content"]}</div>', unsafe_allow_html=True)

    # Input area
    col1, col2 = st.columns([5, 1])

    with col1:
        user_input = st.text_input(
            "Đặt câu hỏi của bạn...",
            key="chat_input",
            placeholder="Ví dụ: Giải thích Tobin's Q là gì? Ngân hàng nào đáng đầu tư nhất?",
            label_visibility="collapsed"
        )

    with col2:
        send_button = st.button("📤 Gửi", use_container_width=True)

    # Xử lý khi người dùng gửi tin nhắn
    if send_button and user_input:
        # Thêm tin nhắn người dùng
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        st.session_state.conversation_history.append({"role": "user", "content": user_input})

        # Lấy phản hồi từ AI
        with st.spinner("🤔 Đang suy nghĩ..."):
            bot_response = get_chatbot_response(user_input, st.session_state.conversation_history, context)

        # Thêm phản hồi của bot
        st.session_state.chat_history.append({"role": "assistant", "content": bot_response})
        st.session_state.conversation_history.append({"role": "assistant", "content": bot_response})

        # Rerun để cập nhật UI
        st.rerun()

    # Nút xóa lịch sử
    if st.button("🗑️ Xóa lịch sử chat"):
        st.session_state.chat_history = []
        st.session_state.conversation_history = []
        st.rerun()

    # Gợi ý câu hỏi
    st.markdown("""
    <div style='background: #F1F5F9; padding: 1rem; border-radius: 10px; margin-top: 1rem;'>
        <p style='margin: 0; font-weight: 600; color: #0F172A;'>💡 Gợi ý câu hỏi:</p>
        <ul style='margin: 0.5rem 0 0 0; color: #475569;'>
            <li>Giải thích Tobin's Q là gì?</li>
            <li>Ngân hàng nào có sức khỏe tài chính tốt nhất?</li>
            <li>So sánh ROE của các ngân hàng</li>
            <li>Phân tích mô hình FGLS cho tôi</li>
            <li>Khuyến nghị đầu tư cho [Tên ngân hàng]?</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)