import streamlit as st
import itertools
import urllib.parse

# ตั้งค่าหน้าเว็บให้สวยงาม
st.set_page_config(page_title="OSINT Social Media Finder", page_icon="🔍", layout="wide")

# ตกแต่ง CSS เล็กน้อยเพื่อความมืออาชีพ
st.markdown("""
    <style>
    .main-title { font-size: 32px; font-weight: bold; color: #1E3A8A; text-align: center; margin-bottom: 10px; }
    .subtitle { font-size: 16px; color: #4B5563; text-align: center; margin-bottom: 30px; }
    .result-card { padding: 15px; border-radius: 10px; background-color: #F3F4F6; margin-bottom: 15px; }
    </style>
""", unsafe_allow_html=True)

st.markdown("<div class='main-title'>🔍 OSINT Social Media Finder</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>ระบบวิเคราะห์นามแฝงและค้นหาบุคคลบนเครือข่ายโซเชียลมีเดีย (สำหรับงานสืบสวนและพัฒนาเทคโนโลยี)</div>", unsafe_allow_html=True)

# พจนานุกรมการแปลงเสียงภาษาไทยเป็นอังกฤษ (Phonetic Mapping)
def get_phonetic_map():
    return {
        "ชาวี": [["ch", "sh"], ["a", "aw"], ["w", "v"], ["ee", "i", "y"]],
        "ปริยากร": [["p", "b"], ["ri", "r"], ["ya", "y"], ["k", "g"], ["o", "or"], ["rn", "n"]]
    }

# ฟังก์ชันอัจฉริยะในการแตกชื่อเป็นความเป็นไปได้ทั้งหมด
def generate_username_variants(thai_text):
    thai_text = thai_text.strip()
    if not thai_text:
        return []
    
    maps = get_phonetic_map()
    
    if "ชาวี" in thai_text:
        components = maps["ชาวี"]
    elif "ปริยากร" in thai_text:
        components = maps["ปริยากร"]
    else:
        return [thai_text.lower(), thai_text.capitalize()]

    combinations = list(itertools.product(*components))
    variants = ["".join(comb) for comb in combinations]
    
    final_variants = []
    for v in variants:
        final_variants.extend([v.lower(), v.capitalize()])
        
    return list(set(final_variants))

# ส่วนอินพุตหน้าเว็บ
col1, col2 = st.columns(2)
with col1:
    first_name = st.text_input("ชื่อ (ภาษาไทย)", placeholder="เช่น ชาวี หรือ ปริยากร")
with col2:
    last_name = st.text_input("นามสกุล (ภาษาไทย - ใส่หรือไม่ก็ได้)", placeholder="เช่น สมาร์ท")

if st.button("👁️ เริ่มกระบวนการค้นหา OSINT", type="primary", use_container_width=True):
    if not first_name:
        st.warning("กรุณากรอกชื่ออย่างน้อยหนึ่งชื่อเพื่อเริ่มค้นหา")
    else:
        name_variants = generate_username_variants(first_name)
        lname_variants = generate_username_variants(last_name) if last_name else [""]
        
        st.subheader(f"📋 ผลการวิเคราะห์ตัวสะกดภาษาอังกฤษที่เป็นไปได้ ({len(name_variants)} รูปแบบ)")
        st.write(", ".join(name_variants[:20]) + ("..." if len(name_variants) > 20 else ""))
        
        st.divider()
        
        st.subheader("🌐 ช่องทางการเชื่อมโยงสืบค้น (Social Media Target Links)")
        tab1, tab2, tab3 = st.tabs(["Facebook", "Instagram", "X (Twitter)"])
        
        combined_names = []
        for fn in name_variants:
            for ln in lname_variants:
                if ln:
                    combined_names.append(f"{fn} {ln}")
                    combined_names.append(f"{fn}.{ln}")
                    combined_names.append(f"{fn}{ln}")
                else:
                    combined_names.append(fn)
                    
        display_names = list(set(combined_names))[:15]
        
        with tab1:
            st.info("💡 การค้นหา Facebook จะใช้ระบบ URL Search เพื่อดึงโปรไฟล์หรือโพสต์ที่เกี่ยวข้องโดยตรง")
            for name in display_names:
                fb_url = f"https://www.facebook.com/search/top/?q={urllib.parse.quote(name)}"
                st.markdown(f"🔹 ค้นหาเป้าหมาย: **{name}** -> [เปิดลิงก์ Facebook Search ↗️]({fb_url})")
                
        with tab2:
            st.info("💡 Instagram ส่วนใหญ่จะใช้ชื่อติดกันในการตั้ง Username ลิงก์ด้านล่างจะเป็นการทดสอบ URL โปรไฟล์โดยตรง")
            for name in display_names:
                clean_name = name.replace(" ", "")
                ig_url = f"https://www.instagram.com/{clean_name}"
                st.markdown(f"📸 ตรวจสอบโปรไฟล์: **@{clean_name}** -> [ลองเปิดดูโปรไฟล์ IG ↗️]({ig_url})")
                
        with tab3:
            st.info("💡 X (Twitter) รองรับทั้งการค้นหาชื่อผู้ใช้ และข้อความที่เกี่ยวข้อง")
            for name in display_names:
                clean_name = name.replace(" ", "")
                x_search_url = f"https://x.com/search?q={urllib.parse.quote(name)}"
                x_profile_url = f"https://x.com/{clean_name}"
                st.markdown(f"🐦 **{name}** -> [ค้นหาโพสต์บน X ↗️]({x_search_url}) | [ลองเข้าโปรไฟล์ ↗️]({x_profile_url})")

        st.success("🕵️‍♂️ **ข้อแนะนำเพิ่มเติมสำหรับงานสืบสวน:** หากต้องการความแม่นยำสูงขึ้น สามารถนำรายชื่อภาษาอังกฤษเหล่านี้ไปใช้ร่วมกับ Google Dorking ในช่องค้นหาหลักได้")
