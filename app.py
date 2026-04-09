import streamlit as st
from supabase import create_client, Client
import os
import zipfile
import io
from PIL import Image

SUPABASE_URL = "https://ohvrbiilokvzzrlefmhc.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im9odnJiaWlsb2t2enpybGVmbWhjIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTMyMjI4NDksImV4cCI6MjA2ODc5ODg0OX0.EGQ5oJTBrVsR9xdM1qd-rJ5D4m4rjMrH3v99TsWUsqU"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

try:
    icon = Image.open("ico.jpg")
    st.set_page_config(page_title="BL1NDM0NK", layout="wide", page_icon=icon)
except:
    st.set_page_config(page_title="BL1NDM0NK", layout="wide")

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0b0e14; color: #ffffff; }
    [data-testid="stHeader"] { background-color: rgba(0,0,0,0); }
    .stTextInput > div > div > input, .stTextArea > div > div > textarea {
        background-color: #161b22; border: 1px solid #30363d; color: white; border-radius: 8px;
    }
    .stButton > button { 
        background-color: #df4c4c; color: white; border-radius: 8px; 
        width: 100%; font-weight: bold; border: none; padding: 12px; transition: 0.3s;
    }
    .stButton > button:hover { background-color: #ff5f5f; box-shadow: 0 0 15px rgba(223, 76, 76, 0.3); }
    .stExpander { border: none !important; background-color: transparent !important; margin-bottom: 10px !important; }
    .stExpander details { border: 1px solid #30363d !important; border-radius: 8px !important; background-color: #161b22 !important; }
    .stExpander summary { padding: 10px !important; font-weight: bold !important; }
    h1, h2, h3, p { color: #f0f6fc !important; }
    .stTabs [data-baseweb="tab-list"] { background-color: transparent; }
    .stTabs [aria-selected="true"] { color: #df4c4c !important; border-bottom-color: #df4c4c !important; }
</style>
""", unsafe_allow_html=True)

if 'access' not in st.session_state: st.session_state.access = False
if 'res' not in st.session_state: st.session_state.res = {}
if 'done' not in st.session_state: st.session_state.done = False

if not st.session_state.access:
    _, col_log, _ = st.columns([1, 1.2, 1])
    with col_log:
        st.markdown("<h1 style='text-align: center;'>BL1NDM0NK LOGIN</h1>", unsafe_allow_html=True)
        u = st.text_input("User")
        p = st.text_input("Pass", type="password")
        if st.button("AUTHENTICATE"):
            q = supabase.table("profiles").select("*").eq("username", u).eq("password", p).execute()
            if len(q.data) > 0:
                st.session_state.access = True
                st.rerun()
            else: st.error("Access denied.")
else:
    c1, c2 = st.columns([9, 1])
    with c1: st.title("BL1NDM0NK SEARCHER")
    with c2: 
        if st.button("Exit"): 
            st.session_state.access = False
            st.rerun()
    st.write("---")
    
    l_col, spacer, r_col = st.columns([1.2, 0.1, 2.7])
    
    with l_col:
        tabs = st.tabs(["☁️ CLOUD", "📁 UPLOAD"])
        with tabs[0]:
            folder = st.text_input("Path", value="txt", disabled=True)
        with tabs[1]:
            user_files = st.file_uploader("Upload .txt", type="txt", accept_multiple_files=True)

        st.markdown("### • KEYWORDS")
        terms = st.text_area("facebook, netflix, paypal", placeholder="Keywords...", height=150)
        
        if st.button("EXECUTE SEARCH"):
            if terms:
                t_list = [x.strip().lower() for x in terms.split(",") if x.strip()]
                st.session_state.res = {x: [] for x in t_list}
                counters_ui = {t: st.empty() for t in t_list}
                data_source = []
                
                if user_files:
                    st.toast("UPLOAD")
                    for f_up in user_files:
                        f_up.seek(0)
                        data_source.extend(f_up.read().decode("utf-8", errors="ignore").splitlines())
                else:
                    st.toast(f"CLOUD ({folder})")
                    if os.path.exists(folder):
                        for f_name in [f for f in os.listdir(folder) if f.endswith('.txt')]:
                            with open(os.path.join(folder, f_name), 'r', encoding='utf-8', errors='ignore') as f:
                                data_source.extend(f.readlines())

                with st.spinner("⚡ Processing..."):
                    for line in data_source:
                        line = line.strip()
                        if not line or any(k in line.lower() for k in ["t.me", "telegram"]): continue
                        
                        clean_line = line.replace(";", ":").replace(" ", ":")
                        parts = clean_line.split(":")
                        
                        if len(parts) >= 3:
                            url_part = ":".join(parts[:-2]).lower()
                            combo_pair = f"{parts[-2]}:{parts[-1]}"
                            
                            for t in t_list:
                                if t in url_part:
                                    if combo_pair not in st.session_state.res[t]:
                                        st.session_state.res[t].append(combo_pair)
                                        if len(st.session_state.res[t]) % 10 == 0 or len(st.session_state.res[t]) == 1:
                                            counters_ui[t].markdown(f"""
                                            <div style="background-color: #161b22; padding: 10px; border-radius: 8px; border-left: 5px solid #df4c4c; margin-bottom: 5px;">
                                                <span style="color: #f0f6fc; font-weight: bold;">📁 {t.upper()}</span>
                                                <span style="float: right; color: #df4c4c; font-weight: bold;">{len(st.session_state.res[t])}</span>
                                            </div>
                                            """, unsafe_allow_html=True)
                
                for c in counters_ui.values(): c.empty()
                st.session_state.done = True
            else: st.error("Keywords are missing.")

    with r_col:
        st.markdown("### • PREVIEW")
        if st.session_state.done:
            total_stock = sum(len(v) for v in st.session_state.res.values())
            st.markdown(f"**STOCK TOTAL: {total_stock}**")
            for k, v in st.session_state.res.items():
                if v:
                    with st.expander(f"📁 {k.upper()} ({len(v)})"):
                        st.code("\n".join(v[:15]), language="text")
                        st.download_button(f"DOWNLOAD {k}", "\n".join(v), f"{k}.txt", key=f"btn_{k}")
            if total_stock > 0:
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w") as z:
                    for k, v in st.session_state.res.items():
                        if v: z.writestr(f"{k}.txt", "\n".join(v))
                st.download_button("📦 DOWNLOAD ALL (ZIP)", buf.getvalue(), "BL1ND_PACK.zip")
        else:
            st.markdown('<div style="background-color: #161b22; border-radius: 12px; padding: 25px; border: 1px solid #30363d; min-height: 520px; display: flex; align-items: center; justify-content: center; color: #444; font-size: 24px; font-weight: bold;">WAITING FOR SCAN</div>', unsafe_allow_html=True)

    st.write("---")
    st.markdown(f"<p style='text-align: right; color: #333;'>BL1NDM0NK v1.0</p>", unsafe_allow_html=True)