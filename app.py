import streamlit as st
import pandas as pd
import os
from datetime import datetime

# --- הגדרות ---
DATA_FILE = "japanita_data.csv"  # שם הקובץ שבו הכל יישמר

# רשימת העובדים (מעודכנת לפי הקובץ שלך)
EMPLOYEES = ["אלי", "ג'יימס", "ג'קיום", "שלום", "שקד", "קני", "ספיר", "פליקס", "ניתאי", "ג'ייסון", "נהוראי", "הראל", "עדן"]

# רשימת המנות והמחירים (ברירת מחדל, ניתן לשינוי בעת ההזנה)
MENU_ITEMS = {
    "מבצע גדול": 3900,
    "מבצע קטן": 1950,
    "מבצע אלי": 1950,
    "ראמן": 0,
    "גיוזה": 0,
    "סלמון": 0,
    "פנקייק": 0,
    "קאסטלה": 0,
    "סושי": 0,
    "שתייה": 0,
    "ארוחה": 0
}

# --- פונקציות מערכת ---
def load_data():
    """טעינת נתונים או יצירת קובץ חדש אם לא קיים"""
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    else:
        columns = ["תאריך", "שעה", "עובד", "פריט", "פעולה", "כמות", "מחיר_ליחידה", "סהכ_כספי"]
        return pd.DataFrame(columns=columns)

def save_transaction(employee, item, action, qty, price):
    """שמירת עסקה חדשה"""
    df = load_data()
    now = datetime.now()
    
    # חישוב הפלוס/מינוס
    real_qty = qty if action == "הוספה" else -qty
    total_price = real_qty * price
    
    new_row = {
        "תאריך": now.strftime("%Y-%m-%d"),
        "שעה": now.strftime("%H:%M:%S"),
        "עובד": employee,
        "פריט": item,
        "פעולה": action,
        "כמות": real_qty,
        "מחיר_ליחידה": price,
        "סהכ_כספי": total_price
    }
    
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(DATA_FILE, index=False)
    return True

# --- עיצוב הדף ---
st.set_page_config(page_title="ג'פניטה - ניהול", page_icon="🍣", layout="wide", initial_sidebar_state="expanded")

# הזרקת CSS ליישור לימין (RTL) מלא
st.markdown("""
    <style>
    body {direction: rtl; text-align: right;}
    .stSelectbox, .stTextInput, .stNumberInput, .stDataFrame {direction: rtl;}
    div[data-testid="stSidebar"] {text-align: right;}
    h1, h2, h3 {text-align: right;}
    </style>
    """, unsafe_allow_html=True)

st.title("🍣 מערכת ניהול ג'פניטה")
st.caption("מערכת דיווח מכירות, חישוב שכר ובונוסים בזמן אמת")

# --- צד ימין: הגדרות משתמש ---
with st.sidebar:
    st.header("👤 פרטי משתמש")
    current_user = st.selectbox("מי מדווח?", EMPLOYEES)
    
    st.divider()
    st.header("⚙️ הגדרות מנהל")
    bonus_percent = st.slider("אחוז בונוס לעובד", 0, 50, 10, format="%d%%") / 100
    
    st.divider()
    if st.button("🗑️ איפוס נתונים (מחיקת הכל)"):
        if os.path.exists(DATA_FILE):
            os.remove(DATA_FILE)
            st.experimental_rerun()

# --- לשוניות ראשיות ---
tab1, tab2, tab3 = st.tabs(["📝 הזנת מכירה", "📊 טבלה שבועית (סיכום)", "📜 היסטוריה מלאה"])

# --- לשונית 1: הזנת מכירה ---
with tab1:
    st.subheader(f"הזנת נתונים עבור: {current_user}")
    
    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
    
    with col1:
        item = st.selectbox("בחר פריט", list(MENU_ITEMS.keys()))
    
    with col2:
        # שליפת מחיר ברירת מחדל אם קיים
        default_price = MENU_ITEMS.get(item, 0)
        price = st.number_input("מחיר ליחידה", value=default_price, step=100)
    
    with col3:
        qty = st.number_input("כמות", min_value=1, value=1, step=1)
        
    with col4:
        action = st.radio("סוג פעולה", ["הוספה", "הורדה"], horizontal=True)

    if st.button("💾 שמור דיווח", type="primary", use_container_width=True):
        save_transaction(current_user, item, action, qty, price)
        st.success(f"נרשם בהצלחה: {qty} יח' {item} ({action})")

# --- לשונית 2: טבלה שבועית ובונוסים ---
with tab2:
    st.subheader("סיכום שבועי וחישוב בונוסים")
    
    df = load_data()
    
    if not df.empty:
        # 1. יצירת טבלת Pivot כמו באקסל (שורות=עובדים, עמודות=פריטים)
        pivot_table = df.pivot_table(
            index="עובד", 
            columns="פריט", 
            values="כמות", 
            aggfunc="sum", 
            fill_value=0
        )
        
        # 2. חישוב נתונים כספיים
        money_stats = df.groupby("עובד")["סהכ_כספי"].sum().reset_index()
        money_stats.columns = ["עובד", "סהכ_הכנסות"]
        
        # חישוב בונוס
        money_stats["בונוס_לתשלום"] = money_stats["סהכ_הכנסות"] * bonus_percent
        
        # איחוד הטבלאות (כמויות + כסף)
        final_table = pivot_table.merge(money_stats, on="עובד", how="left").fillna(0)
        
        # הגדרת העובד כאינדקס לתצוגה יפה
        final_table.set_index("עובד", inplace=True)
        
        # עיצוב המספרים (כסף)
        st.dataframe(
            final_table.style.format({
                "סהכ_הכנסות": "₪{:,.0f}",
                "בונוס_לתשלום": "₪{:,.0f}"
            }).background_gradient(subset=["סהכ_הכנסות"], cmap="Greens"),
            use_container_width=True
        )
        
        # מטריקות מהירות למעלה
        total_income = df["סהכ_כספי"].sum()
        total_bonus = total_income * bonus_percent
        
        m1, m2, m3 = st.columns(3)
        m1.metric("סה\"כ הכנסות כללי", f"₪{total_income:,.0f}")
        m2.metric("סה\"כ בונוסים לחלוקה", f"₪{total_bonus:,.0f}")
        m3.metric("מספר עסקאות", len(df))
        
    else:
        st.info("אין נתונים להצגה כרגע.")

# --- לשונית 3: היסטוריה ---
with tab3:
    st.subheader("תיעוד פעולות מלא")
    df = load_data()
    if not df.empty:
        # הצגת הטבלה מהסוף להתחלה (חדש למעלה)
        st.dataframe(df.iloc[::-1], use_container_width=True)
        
        # כפתור הורדה לאקסל
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "📥 הורד נתונים לקובץ CSV (אקסל)",
            data=csv,
            file_name="japanita_backup.csv",
            mime="text/csv",
        )
    else:
        st.write("היומן ריק.")