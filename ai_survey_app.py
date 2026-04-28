# ============================================================================
# AI 產業趨勢調查問卷應用程式 (Streamlit 版本)
# ============================================================================
# 檔案名稱: ai_survey_app.py
# 功能說明: 專業 AI 產業問卷系統，包含問卷填寫、數據儲存、統計儀表板
# 開發框架: Streamlit + Pandas + Plotly
# 作者: AI Assistant
# 版本: 1.0
# ============================================================================

# ----------------------------------------------------------------------------
# 第 0 部分: 匯入所需函式庫
# ----------------------------------------------------------------------------
import streamlit as st          # Streamlit 框架，用於建立 Web 介面
import pandas as pd             # Pandas 資料處理，用於讀寫 CSV 和數據分析
import plotly.express as px     # Plotly 互動式圖表，用於資料視覺化
import plotly.graph_objects as go  # Plotly 底層圖表工具，用於複雜圖形
from datetime import datetime   # 時間處理，用於記錄填答時間戳記
import json                     # JSON 處理，用於設定檔（預留擴充）
import os                       # 作業系統介面，用於目錄和檔案操作
from pathlib import Path        # 路徑處理，跨平台相容的路徑操作

# ----------------------------------------------------------------------------
# 第 1 部分: 頁面基本配置與自訂樣式
# ----------------------------------------------------------------------------

# 設定 Streamlit 頁面屬性（必須是第一條 Streamlit 指令）
st.set_page_config(
    page_title="AI 產業趨勢調查 2026",  # 瀏覽器標籤頁標題
    page_icon="🤖",                      # 瀏覽器標籤頁圖示
    layout="wide",                       # 使用寬版佈局（適合儀表板）
    initial_sidebar_state="expanded"     # 側邊欄預設展開
)

# ----------------------------------------------------------------------------
# 自訂 CSS 樣式表
# 功能: 美化問卷介面，提升使用者體驗
# 說明: 使用 HTML/CSS 覆蓋 Streamlit 預設樣式
# ----------------------------------------------------------------------------
st.markdown("""
<style>
    /* 主容器背景 - 漸層紫色背景 */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* 問卷卡片樣式 - 白色圓角卡片，帶陰影 */
    .survey-card {
        background: white;           /* 白色背景 */
        padding: 2rem;              /* 內邊距 2rem */
        border-radius: 20px;        /* 圓角 20px */
        box-shadow: 0 10px 40px rgba(0,0,0,0.1);  /* 陰影效果 */
        margin-bottom: 2rem;        /* 底部外邊距 */
    }
    
    /* 進度條樣式 - 漸層紫色 */
    .stProgress > div > div {
        background: linear-gradient(90deg, #667eea, #764ba2);
    }
    
    /* 主標題樣式 - 漸層文字效果 */
    h1 {
        background: linear-gradient(135deg, #667eea, #764ba2);
        -webkit-background-clip: text;  /* 背景裁剪到文字 */
        -webkit-text-fill-color: transparent;  /* 文字透明顯示背景 */
        font-weight: 800;               /* 粗體 */
    }
    
    /* 統計卡片樣式 - 淺色漸層背景 */
    .stat-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* 統計數字樣式 - 醒目紫色大字 */
    .stat-number {
        font-size: 2.5rem;
        font-weight: bold;
        color: #667eea;
    }
</style>
""", unsafe_allow_html=True)   # unsafe_allow_html=True 允許嵌入 HTML/CSS

# ----------------------------------------------------------------------------
# 第 2 部分: 資料儲存設定
# ----------------------------------------------------------------------------

# 定義資料目錄路徑（使用 Path 物件，跨平台相容）
DATA_DIR = Path("survey_data")          # 問卷資料目錄
RESULTS_FILE = DATA_DIR / "ai_survey_results.csv"  # 結果儲存檔案
CONFIG_FILE = DATA_DIR / "survey_config.json"      # 設定檔（預留）

# ----------------------------------------------------------------------------
# 函式: init_storage()
# 功能: 初始化資料儲存系統
# 說明: 建立資料目錄和 CSV 檔案（如果不存在）
# 參數: 無
# 回傳: 無
# ----------------------------------------------------------------------------
def init_storage():
    """初始化資料儲存，建立必要的目錄和檔案"""
    # 建立資料目錄（如果不存在），exist_ok=True 避免目錄已存在時報錯
    DATA_DIR.mkdir(exist_ok=True)
    
    # 檢查結果檔案是否存在
    if not RESULTS_FILE.exists():
        # 定義 CSV 欄位名稱（所有問卷題目的欄位）
        columns = [
            "timestamp",           # 填答時間戳記
            "respondent_id",       # 填答者唯一識別碼
            "company_size",        # 公司規模
            "role",                # 職位
            "industry",            # 所屬行業
            "ai_experience",       # AI 相關經驗年資
            # AI 使用情況
            "ai_tools_used",       # 使用的 AI 工具（多選）
            "use_cases",           # 應用場景（多選）
            "daily_usage_hours",   # 每日使用時數
            "investment_level",    # 投資規模
            "roi_perception",      # ROI 感知評分
            # 模型偏好
            "preferred_models",    # 偏好模型（多選）
            "critical_features",   # 關鍵因素（多選）
            "accuracy_satisfaction",  # 準確性滿意度
            "speed_satisfaction",     # 速度滿意度
            "cost_satisfaction",      # 成本滿意度
            # 挑戰與趨勢
            "main_challenges",     # 主要挑戰（多選）
            "ethical_concerns",    # 倫理考量（多選）
            "adoption_barriers",   # 採用障礙（多選）
            "future_investment",   # 未來投資計畫
            # 開放問題
            "killer_app",          # 殺手級應用預測
            "feedback"             # 綜合反饋
        ]
        # 建立空的 DataFrame
        df = pd.DataFrame(columns=columns)
        # 寫入 CSV 檔案，utf-8-sig 編碼確保 Excel 正確開啟中文
        df.to_csv(RESULTS_FILE, index=False, encoding='utf-8-sig')

# ----------------------------------------------------------------------------
# 函式: save_response(data)
# 功能: 儲存單份問卷回答到 CSV 檔案
# 說明: 將字典格式的回答資料追加到現有資料後面
# 參數: data (dict) - 問卷回答資料字典
# 回傳: bool - 儲存成功回傳 True，失敗回傳 False
# ----------------------------------------------------------------------------
def save_response(data: dict):
    """儲存單筆問卷結果到 CSV 檔案"""
    try:
        # 讀取現有的 CSV 資料
        df = pd.read_csv(RESULTS_FILE, encoding='utf-8-sig')
        
        # 建立新的一筆資料（單列 DataFrame）
        new_row = pd.DataFrame([data])
        
        # 將新資料追加到原有資料後面（垂直合併）
        df = pd.concat([df, new_row], ignore_index=True)
        
        # 寫回 CSV 檔案（覆寫）
        df.to_csv(RESULTS_FILE, index=False, encoding='utf-8-sig')
        return True   # 儲存成功
    except Exception as e:
        # 發生錯誤時印出錯誤訊息（便於除錯）
        print(f"儲存失敗: {e}")
        return False  # 儲存失敗

# ----------------------------------------------------------------------------
# 函式: load_responses()
# 功能: 載入所有已收集的問卷回答
# 說明: 從 CSV 檔案讀取所有資料，若檔案不存在則回傳空 DataFrame
# 參數: 無
# 回傳: pd.DataFrame - 所有問卷回答資料
# ----------------------------------------------------------------------------
def load_responses():
    """載入所有問卷回答"""
    if RESULTS_FILE.exists():
        # 檔案存在：讀取並回傳
        return pd.read_csv(RESULTS_FILE, encoding='utf-8-sig')
    else:
        # 檔案不存在：回傳空的 DataFrame
        return pd.DataFrame()

# ----------------------------------------------------------------------------
# 第 3 部分: 輔助函式
# ----------------------------------------------------------------------------

# ----------------------------------------------------------------------------
# 函式: generate_respondent_id()
# 功能: 產生唯一填答者識別碼
# 說明: 格式 AI + 時間戳記 + 隨機碼，確保唯一性
# 參數: 無
# 回傳: str - 唯一識別碼
# ----------------------------------------------------------------------------
def generate_respondent_id():
    """產生唯一的填答者 ID"""
    # 格式: AI + 年月日時分秒 + 4位隨機十六進制數
    return f"AI{datetime.now().strftime('%Y%m%d%H%M%S')}{os.urandom(2).hex()}"

# ----------------------------------------------------------------------------
# 函式: calculate_progress()
# 功能: 計算問卷填寫進度百分比
# 說明: 根據當前所在章節計算完成度
# 參數: 無（使用 st.session_state.current_section）
# 回傳: float - 進度百分比（0.0 ~ 1.0）
# ----------------------------------------------------------------------------
def calculate_progress():
    """計算問卷完成進度"""
    # 檢查 session_state 中是否有 current_section 變數
    if 'current_section' not in st.session_state:
        return 0.0   # 尚未開始，進度 0%
    
    # 定義問卷章節順序（共 5 個章節）
    sections = ["基本信息", "AI使用情況", "模型偏好", "挑戰與趨勢", "反饋建議"]
    
    # 建立章節名稱到進度的映射表（索引+1 / 總章節數）
    progress_map = {sec: (i + 1) / len(sections) for i, sec in enumerate(sections)}
    
    # 回傳當前章節對應的進度，若找不到則回傳 0
    return progress_map.get(st.session_state.current_section, 0.0)

# ----------------------------------------------------------------------------
# 第 4 部分: 問卷頁面元件
# 每個函式對應一個問卷章節頁面
# ----------------------------------------------------------------------------

# ----------------------------------------------------------------------------
# 函式: section_intro()
# 功能: 歡迎頁面 / 問卷首頁
# 說明: 顯示問卷說明、統計數字、開始按鈕
# ----------------------------------------------------------------------------
def section_intro():
    """歡迎頁面 - 問卷首頁"""
    # 使用自訂卡片容器顯示標題
    st.markdown("""
    <div class="survey-card">
        <h1 style="text-align: center;">🤖 AI 產業趨勢調查 2026</h1>
        <p style="text-align: center; font-size: 1.2rem; color: #666;">
            探索人工智慧在各行業的應用現狀與未來趨勢
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # 顯示三個關鍵指標（水平排列三欄）
    col1, col2, col3 = st.columns(3)
    with col1:
        # 指標1: 全球企業 AI 採用率
        st.metric("🌍 全球企業AI採用率", "72%", "+15%", 
                  help="相比2025年增長15個百分點")
    with col2:
        # 指標2: 平均 AI 投資回報
        st.metric("💰 平均AI投資回報", "3.5x", "+0.8x",
                  help="每投入1元獲得3.5元回報")
    with col3:
        # 指標3: 參與調研企業數
        st.metric("🏢 參與調研企業", "2,500+", "全球範圍")
    
    st.markdown("---")  # 分隔線
    
    # 問卷說明區塊（使用 info 資訊框）
    st.info("""
    📋 **調查說明**：
    - 本問卷約需 5-8 分鐘完成
    - 所有資料將匿名處理，僅用於產業分析
    - 完成後可查看即時統計結果
    """)
    
    # 同意條款勾選框
    agree = st.checkbox("我同意參與本次調查，並提供真實資訊", value=False)
    
    # 開始按鈕（僅在同意條款後啟用）
    if agree:
        if st.button("🚀 開始填寫問卷", type="primary", use_container_width=True):
            # 設定當前章節為「基本信息」
            st.session_state.current_section = "基本信息"
            # 產生唯一填答者 ID
            st.session_state.respondent_id = generate_respondent_id()
            # 重新執行程式以更新頁面
            st.rerun()

# ----------------------------------------------------------------------------
# 函式: section_basic_info()
# 功能: 第一部分 - 基本資料收集
# 說明: 收集公司規模、職位、產業、AI 經驗等人口統計變數
# ----------------------------------------------------------------------------
def section_basic_info():
    """第一部分：基本資料"""
    st.markdown('<div class="survey-card">', unsafe_allow_html=True)
    st.subheader("📝 第一部分：基本資訊")
    
    # 使用兩欄佈局（左右並排）
    col1, col2 = st.columns(2)
    
    with col1:
        # 問題1: 公司規模
        company_size = st.selectbox(
            "公司規模",
            ["創業公司 (1-50人)", "中小企業 (51-500人)", 
             "大型企業 (501-5000人)", "超大型企業 (5000人以上)",
             "學術/研究機構", "個人開發者/自由職業"]
        )
        
        # 問題2: 職位
        role = st.selectbox(
            "您的職位",
            ["C-level/創始人", "部門負責人/總監", "技術開發人員",
             "產品經理", "資料分析師", "市場/銷售", "研究人員", "其他"]
        )
    
    with col2:
        # 問題3: 所屬行業
        industry = st.selectbox(
            "所屬行業",
            ["科技/網際網路", "金融/保險", "醫療健康", "製造業", 
             "零售/電商", "教育", "諮詢/專業服務", "政府/非營利", "其他"]
        )
        
        # 問題4: AI 相關經驗（使用滑塊式選取器）
        ai_experience = st.select_slider(
            "AI 相關工作經驗",
            options=["< 6個月", "6個月-1年", "1-2年", "2-3年", "3-5年", "5年以上"],
            value="1-2年"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 導航按鈕
    col1, col2 = st.columns([1, 5])
    with col2:
        if st.button("下一步 →", type="primary"):
            # 儲存基本資料到 session_state
            st.session_state.basic_info = {
                "company_size": company_size,
                "role": role,
                "industry": industry,
                "ai_experience": ai_experience
            }
            # 切換到下一個章節
            st.session_state.current_section = "AI使用情況"
            st.rerun()
    
    # 返回首頁按鈕
    if st.button("← 返回首頁"):
        st.session_state.current_section = "intro"
        st.rerun()

# ----------------------------------------------------------------------------
# 函式: section_ai_usage()
# 功能: 第二部分 - AI 使用情況調查
# 說明: 收集 AI 工具使用、應用場景、使用時長、投資規模等資訊
# ----------------------------------------------------------------------------
def section_ai_usage():
    """第二部分：AI 使用情況"""
    st.markdown('<div class="survey-card">', unsafe_allow_html=True)
    st.subheader("🚀 第二部分：AI 使用情況")
    
    # 問題1: 使用的 AI 工具（多選）
    ai_tools = st.multiselect(
        "您或您的團隊正在使用哪些 AI 工具？（可多選）",
        ["ChatGPT/Claude/Gemini", "Midjourney/DALL-E/Stable Diffusion",
         "GitHub Copilot", "AutoGPT/LangChain", "企業級 LLM（自研/定製）",
         "AI 資料分析工具", "AI 客服機器人", "RAG 知識庫系統", "其他"]
    )
    
    # 問題2: 應用場景（多選）
    use_cases = st.multiselect(
        "AI 主要應用於哪些場景？（可多選）",
        ["內容生成/文案", "程式碼開發", "資料分析/洞察", "客戶服務/支援",
         "產品設計", "市場調研", "內部知識管理", "自動化流程", "其他"]
    )
    
    # 問題3: 每日使用時數（滑桿）
    usage_hours = st.slider(
        "團隊成員平均每天使用 AI 工具的時長",
        min_value=0, max_value=8, value=2, step=1,
        help="估算值即可"
    )
    
    # 問題4: 投資規模（單選）
    investment = st.radio(
        "公司在 AI 方面的年度投資規模",
        ["< $10K", "$10K - $50K", "$50K - $200K", "$200K - $1M", "> $1M", "暫未投資"],
        horizontal=True  # 水平排列選項
    )
    
    # 問題5: ROI 感知（滑塊式選取）
    roi = st.select_slider(
        "AI 投資回報感知",
        options=["非常差", "較差", "一般", "較好", "非常好", "難以評估"],
        value="一般"
    )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 雙按鈕導航（上一步 / 下一步）
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← 上一步"):
            st.session_state.current_section = "基本信息"
            st.rerun()
    with col2:
        if st.button("下一步 →", type="primary"):
            # 儲存 AI 使用情況到 session_state
            st.session_state.ai_usage = {
                "ai_tools_used": ", ".join(ai_tools) if ai_tools else "未使用",
                "use_cases": ", ".join(use_cases) if use_cases else "未指定",
                "daily_usage_hours": usage_hours,
                "investment_level": investment,
                "roi_perception": roi
            }
            st.session_state.current_section = "模型偏好"
            st.rerun()

# ----------------------------------------------------------------------------
# 函式: section_model_preferences()
# 功能: 第三部分 - 模型偏好與性能評估
# 說明: 收集偏好模型、關鍵選擇因素、各項滿意度評分
# ----------------------------------------------------------------------------
def section_model_preferences():
    """第三部分：模型偏好與性能評估"""
    st.markdown('<div class="survey-card">', unsafe_allow_html=True)
    st.subheader("🎯 第三部分：模型偏好與性能評估")
    
    # 問題1: 偏好的基礎模型（多選）
    preferred_models = st.multiselect(
        "首選的基礎模型（可多選）",
        ["GPT-4/4o", "Claude 3.5/3", "Gemini 1.5/Pro", "LLaMA 3", 
         "通義千問", "文心一言", "DeepSeek", "其他開源模型"]
    )
    
    # 問題2: 關鍵選擇因素（多選）
    critical_features = st.multiselect(
        "選擇 AI 模型時最關鍵的因素（可多選）",
        ["準確性", "推理速度", "成本", "上下文長度", "多模態能力",
         "可定製性", "資料隱私", "易用性", "生態系統"]
    )
    
    # 問題3: 三項滿意度評分（三欄並排）
    col1, col2, col3 = st.columns(3)
    with col1:
        accuracy = st.select_slider(
            "準確性滿意度",
            options=["非常不滿意", "不滿意", "一般", "滿意", "非常滿意"],
            value="一般"
        )
    with col2:
        speed = st.select_slider(
            "響應速度滿意度",
            options=["非常不滿意", "不滿意", "一般", "滿意", "非常滿意"],
            value="滿意"
        )
    with col3:
        cost = st.select_slider(
            "成本滿意度",
            options=["非常不滿意", "不滿意", "一般", "滿意", "非常滿意"],
            value="一般"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 雙按鈕導航
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← 上一步"):
            st.session_state.current_section = "AI使用情況"
            st.rerun()
    with col2:
        if st.button("下一步 →", type="primary"):
            # 儲存模型偏好到 session_state
            st.session_state.model_prefs = {
                "preferred_models": ", ".join(preferred_models) if preferred_models else "未指定",
                "critical_features": ", ".join(critical_features),
                "accuracy_satisfaction": accuracy,
                "speed_satisfaction": speed,
                "cost_satisfaction": cost
            }
            st.session_state.current_section = "挑戰與趨勢"
            st.rerun()

# ----------------------------------------------------------------------------
# 函式: section_challenges()
# 功能: 第四部分 - 挑戰與未來趨勢
# 說明: 收集主要挑戰、倫理考量、採用障礙、未來投資計畫
# ----------------------------------------------------------------------------
def section_challenges():
    """第四部分：挑戰與未來趨勢"""
    st.markdown('<div class="survey-card">', unsafe_allow_html=True)
    st.subheader("⚠️ 第四部分：挑戰與未來趨勢")
    
    # 問題1: 主要挑戰（多選）
    challenges = st.multiselect(
        "AI 應用面臨的主要挑戰（可多選）",
        ["資料品質/可用性", "成本過高", "人才短缺", "安全/隱私顧慮",
         "整合難度大", "效果不如預期", "法規合規問題", "缺乏明確戰略"]
    )
    
    # 問題2: 倫理考量（多選）
    ethical = st.multiselect(
        "最關心的 AI 倫理問題（可多選）",
        ["資料隱私保護", "演算法偏見/公平性", "內容版權問題", "就業影響",
         "深度偽造/濫用", "透明度和可解釋性", "責任歸屬"]
    )
    
    # 問題3: 採用障礙（多選）
    barriers = st.multiselect(
        "阻礙貴公司進一步採用 AI 的主要因素（可多選）",
        ["預算限制", "技術能力不足", "管理層不支援", "缺乏明確用例",
         "資料基礎設施不完善", "安全合規顧慮"]
    )
    
    # 問題4: 未來投資計畫（單選）
    future_investment = st.radio(
        "未來 12 個月在 AI 方面的投資計畫",
        ["大幅增加 (+50%以上)", "適度增加 (+20-50%)", "保持不變", 
         "略有減少", "全面停止", "不確定"],
        horizontal=True
    )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 雙按鈕導航
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← 上一步"):
            st.session_state.current_section = "模型偏好"
            st.rerun()
    with col2:
        if st.button("下一步 →", type="primary"):
            # 儲存挑戰與趨勢到 session_state
            st.session_state.challenges = {
                "main_challenges": ", ".join(challenges) if challenges else "無",
                "ethical_concerns": ", ".join(ethical) if ethical else "無",
                "adoption_barriers": ", ".join(barriers) if barriers else "無",
                "future_investment": future_investment
            }
            st.session_state.current_section = "反饋建議"
            st.rerun()

# ----------------------------------------------------------------------------
# 函式: section_feedback()
# 功能: 第五部分 - 開放式反饋
# 說明: 收集殺手級應用預測和綜合建議
# ----------------------------------------------------------------------------
def section_feedback():
    """第五部分：開放式反饋"""
    st.markdown('<div class="survey-card">', unsafe_allow_html=True)
    st.subheader("💡 第五部分：開放反饋")
    
    # 問題1: 殺手級應用預測（文字區域）
    killer_app = st.text_area(
        "您認為 AI 下一個『殺手級應用』會是什麼？",
        placeholder="例如：AI 代理自動化工作流程、即時多模態互動、個人化 AI 助理...",
        height=100
    )
    
    # 問題2: 綜合反饋（文字區域）
    feedback = st.text_area(
        "對 AI 產業發展的其他建議或期望",
        placeholder="您對 AI 工具、政策、教育等方面有什麼建議？",
        height=150
    )
    
    st.markdown("---")
    
    # 提交按鈕（置中顯示）
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        submit = st.button("✅ 提交問卷", type="primary", use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 返回上一步按鈕
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← 上一步"):
            st.session_state.current_section = "挑戰與趨勢"
            st.rerun()
    
    # 提交問卷的處理邏輯
    if submit:
        # 合併所有章節的答案成為完整資料字典
        all_data = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),  # 時間戳記
            "respondent_id": st.session_state.respondent_id,             # 填答者 ID
            # 展開基本資料字典
            **st.session_state.basic_info,
            # 展開 AI 使用情況字典
            **st.session_state.ai_usage,
            # 展開模型偏好字典
            **st.session_state.model_prefs,
            # 展開挑戰與趨勢字典
            **st.session_state.challenges,
            # 開放式問題
            "killer_app": killer_app,
            "feedback": feedback
        }
        
        # 儲存到 CSV 檔案
        save_response(all_data)
        
        # 設定為完成狀態
        st.session_state.current_section = "completed"
        st.session_state.submitted = True
        st.rerun()

# ----------------------------------------------------------------------------
# 函式: section_completed()
# 功能: 問卷完成頁面
# 說明: 感謝填答者，提供查詢統計儀表板的入口
# ----------------------------------------------------------------------------
def section_completed():
    """問卷完成頁面"""
    # 顯示氣球動畫效果（慶祝完成）
    st.balloons()
    
    # 感謝訊息
    st.markdown("""
    <div class="survey-card" style="text-align: center;">
        <h1>🎉 感謝您的參與！</h1>
        <p style="font-size: 1.2rem; margin: 2rem 0;">
            您的見解將幫助我們更好地理解 AI 產業的現狀與未來。
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # 兩個按鈕選項
    if st.button("📊 查看即時統計結果", type="primary", use_container_width=True):
        st.session_state.current_section = "dashboard"
        st.rerun()
    
    if st.button("填寫新的問卷"):
        # 清除所有 session_state 變數，重新開始
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# ----------------------------------------------------------------------------
# 第 5 部分: 統計儀表板
# ----------------------------------------------------------------------------

# ----------------------------------------------------------------------------
# 函式: show_dashboard()
# 功能: 資料視覺化儀表板
# 說明: 顯示已收集問卷的統計分析和互動式圖表
# ----------------------------------------------------------------------------
def show_dashboard():
    """顯示統計儀表板"""
    st.markdown('<div class="survey-card">', unsafe_allow_html=True)
    st.subheader("📊 AI 產業調查即時統計")
    
    # 載入所有已回答的問卷資料
    df = load_responses()
    
    # 檢查是否有資料
    if df.empty:
        st.warning("暫無資料，成為第一個提交問卷的人吧！")
        if st.button("← 返回首頁"):
            st.session_state.current_section = "intro"
            st.rerun()
        return
    
    # ------------------------------------------------------------------------
    # 統計概覽卡片區塊（4 個關鍵指標）
    # ------------------------------------------------------------------------
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # 指標1: 總填答人數
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(df)}</div>
            <div>受訪者總數</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # 指標2: 最常見的公司規模（眾數）
        if 'company_size' in df.columns and not df['company_size'].dropna().empty:
            companies = df['company_size'].value_counts().idxmax()
            display_name = companies[:10] + "..." if len(companies) > 10 else companies
        else:
            display_name = "N/A"
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{display_name}</div>
            <div>主流公司規模</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        # 指標3: AI 採用率（至少使用一種 AI 工具的比例）
        if 'ai_tools_used' in df.columns:
            ai_users = (df['ai_tools_used'] != "未使用").sum()
            adoption_rate = (ai_users / len(df)) * 100
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{adoption_rate:.0f}%</div>
                <div>AI 採用率</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="stat-card">
                <div class="stat-number">N/A</div>
                <div>AI 採用率</div>
            </div>
            """, unsafe_allow_html=True)
    
    with col4:
        # 指標4: 平均每日使用時數
        if 'daily_usage_hours' in df.columns:
            avg_hours = pd.to_numeric(df['daily_usage_hours'], errors='coerce').mean()
            avg_hours = avg_hours if pd.notna(avg_hours) else 0
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{avg_hours:.1f}h</div>
                <div>日均使用時長</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="stat-card">
                <div class="stat-number">N/A</div>
                <div>日均使用時長</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ------------------------------------------------------------------------
    # 圖表1: 行業分布（圓餅圖）
    # ------------------------------------------------------------------------
    if 'industry' in df.columns:
        st.subheader("🏢 受訪者行業分布")
        industry_counts = df['industry'].value_counts()
        fig1 = px.pie(
            values=industry_counts.values, 
            names=industry_counts.index, 
            title="行業構成",
            color_discrete_sequence=px.colors.sequential.Purples_r
        )
        fig1.update_layout(height=400)
        st.plotly_chart(fig1, use_container_width=True)
    
    # ------------------------------------------------------------------------
    # 圖表2: AI 工具使用排行（水平長條圖）
    # ------------------------------------------------------------------------
    if 'ai_tools_used' in df.columns:
        st.subheader("🛠️ AI 工具使用排行")
        
        # 處理多選欄位：將每個回答按分號拆分
        all_tools = []
        for tools in df['ai_tools_used'].dropna():
            if tools != "未使用":
                # 分割多選值（儲存格式為 "選項A; 選項B"）
                all_tools.extend([t.strip() for t in tools.split(';')])
        
        if all_tools:
            tool_counts = pd.Series(all_tools).value_counts().head(8)
            fig2 = px.bar(
                x=tool_counts.values, 
                y=tool_counts.index, 
                orientation='h',
                title="最受歡迎的 AI 工具",
                color=tool_counts.values,
                color_continuous_scale=px.colors.sequential.Purples
            )
            fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("尚無 AI 工具使用資料")
    
    # ------------------------------------------------------------------------
    # 圖表3: 滿意度雷達圖
    # ------------------------------------------------------------------------
    st.subheader("⭐ 性能滿意度分析")
    
    satisfaction_cols = ['accuracy_satisfaction', 'speed_satisfaction', 'cost_satisfaction']
    
    if all(col in df.columns for col in satisfaction_cols):
        # 滿意度文字轉換為數值（1-5分）
        sat_map = {
            "非常不滿意": 1,
            "不滿意": 2,
            "一般": 3,
            "滿意": 4,
            "非常滿意": 5
        }
        
        avg_scores = []
        labels = ["準確性", "響應速度", "成本"]
        
        for col in satisfaction_cols:
            # 將文字滿意度轉換為數值
            scores = df[col].dropna().map(sat_map)
            avg = scores.mean() if not scores.empty else 0
            avg_scores.append(avg)
        
        # 建立雷達圖
        fig3 = go.Figure(data=go.Scatterpolar(
            r=avg_scores,
            theta=labels,
            fill='toself',
            marker=dict(color='#667eea'),
            line=dict(color='#667eea', width=2)
        ))
        fig3.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 5],
                    tickvals=[1, 2, 3, 4, 5],
                    ticktext=["非常不滿意", "不滿意", "一般", "滿意", "非常滿意"]
                )
            ),
            height=450,
            showlegend=False
        )
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("尚無滿意度資料")
    
    # ------------------------------------------------------------------------
    # 圖表4: 未來投資意向（長條圖）
    # ------------------------------------------------------------------------
    if 'future_investment' in df.columns:
        st.subheader("💰 未來投資計畫")
        invest_counts = df['future_investment'].value_counts()
        fig4 = px.bar(
            x=invest_counts.index,
            y=invest_counts.values,
            title="未來 12 個月 AI 投資意向",
            color=invest_counts.values,
            color_continuous_scale='Purples'
        )
        fig4.update_layout(height=400)
        st.plotly_chart(fig4, use_container_width=True)
    
    # ------------------------------------------------------------------------
    # 圖表5: 公司規模 vs AI 採用率（堆疊長條圖）
    # ------------------------------------------------------------------------
    if 'company_size' in df.columns and 'ai_tools_used' in df.columns:
        st.subheader("📈 公司規模 vs AI 採用率")
        
        # 計算各規模公司的 AI 採用率
        adoption_by_size = []
        for size in df['company_size'].unique():
            size_df = df[df['company_size'] == size]
            total = len(size_df)
            users = (size_df['ai_tools_used'] != "未使用").sum()
            rate = (users / total * 100) if total > 0 else 0
            adoption_by_size.append({"公司規模": size, "AI 採用率 (%)": rate})
        
        adoption_df = pd.DataFrame(adoption_by_size)
        fig5 = px.bar(
            adoption_df,
            x="公司規模",
            y="AI 採用率 (%)",
            title="不同規模企業的 AI 採用率",
            color="AI 採用率 (%)",
            color_continuous_scale='Purples'
        )
        fig5.update_layout(height=400)
        st.plotly_chart(fig5, use_container_width=True)
    
    st.markdown("---")
    
    # ------------------------------------------------------------------------
    # 資料匯出功能
    # ------------------------------------------------------------------------
    col1, col2 = st.columns([1, 3])
    with col1:
        # 將 DataFrame 轉換為 CSV 字串供下載
        csv_data = df.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 下載完整資料 (CSV)",
            data=csv_data,
            file_name=f"ai_survey_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    with col2:
        if st.button("← 返回首頁"):
            st.session_state.current_section = "intro"
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# 第 6 部分: 主程式（路由控制）
# ----------------------------------------------------------------------------

def main():
    """主程式入口 - 負責頁面路由"""
    
    # 初始化資料儲存
    init_storage()
    
    # 初始化 session_state 變數（如果不存在）
    if 'current_section' not in st.session_state:
        st.session_state.current_section = "intro"
    
    # ------------------------------------------------------------------------
    # 側邊欄：顯示進度與說明
    # ------------------------------------------------------------------------
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=60)
        st.markdown("### 🤖 AI 產業調查")
        st.markdown("---")
        
        # 顯示目前章節狀態
        current = st.session_state.current_section
        
        # 章節狀態對照表
        section_status = {
            "intro": "🏠 首頁",
            "基本信息": "📝 基本資訊",
            "AI使用情況": "🚀 AI 使用情況",
            "模型偏好": "🎯 模型偏好",
            "挑戰與趨勢": "⚠️ 挑戰與趨勢",
            "反饋建議": "💡 反饋建議",
            "completed": "🎉 完成",
            "dashboard": "📊 資料看板"
        }
        
        # 顯示當前位置
        if current in section_status:
            st.markdown(f"**目前位置：** {section_status[current]}")
        
        st.markdown("---")
        
        # 顯示進度條（僅在填寫問卷時顯示）
        if current in ["基本信息", "AI使用情況", "模型偏好", "挑戰與趨勢", "反饋建議"]:
            progress = calculate_progress()
            st.progress(progress, text=f"問卷完成度 {int(progress * 100)}%")
        
        st.markdown("---")
        st.caption("💡 本調查由 AI 產業研究團隊發起")
        st.caption("📧 問題回饋: survey@ai-research.com")
    
    # ------------------------------------------------------------------------
    # 路由表：根據 current_section 顯示對應頁面
    # ------------------------------------------------------------------------
    
    if st.session_state.current_section == "intro":
        section_intro()
    elif st.session_state.current_section == "基本信息":
        section_basic_info()
    elif st.session_state.current_section == "AI使用情況":
        section_ai_usage()
    elif st.session_state.current_section == "模型偏好":
        section_model_preferences()
    elif st.session_state.current_section == "挑戰與趨勢":
        section_challenges()
    elif st.session_state.current_section == "反饋建議":
        section_feedback()
    elif st.session_state.current_section == "completed":
        section_completed()
    elif st.session_state.current_section == "dashboard":
        show_dashboard()
    else:
        # 預設顯示首頁
        section_intro()


# ----------------------------------------------------------------------------
# 程式執行起點
# ----------------------------------------------------------------------------
if __name__ == "__main__":
    main()