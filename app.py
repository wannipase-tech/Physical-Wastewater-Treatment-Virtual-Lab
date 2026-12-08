import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np

# ==========================================
# 1. ตั้งค่าหน้าเว็บ (Page Configuration)
# ==========================================
st.set_page_config(
    page_title="Physical Wastewater Treatment Virtual Lab",
    page_icon="💧",
    layout="wide"
)

if "lab_records" not in st.session_state:
    st.session_state.lab_records = []

st.title("💧 ห้องปฏิบัติการจำลอง: ระบบบำบัดน้ำเสียทางกายภาพ")
st.markdown("**Physical Wastewater Treatment Virtual Lab** — *Bar Screen • Grit Chamber • EQ Tank • Primary Sedimentation Tank*")

# ==========================================
# 2. แถบควบคุมด้านซ้าย (Sidebar Controls)
# ==========================================
st.sidebar.header("👤 ข้อมูลนักศึกษา (Student Info)")
student_name = st.sidebar.text_input("ชื่อ-นามสกุล (Name)", placeholder="เช่น นายสมชาย ใจดี")
student_id = st.sidebar.text_input("รหัสนักศึกษา (Student ID)", placeholder="เช่น 66010123")

st.sidebar.markdown("---")
st.sidebar.header("🎯 1. เลือกสถานการณ์ (Case Study)")
scenario = st.sidebar.selectbox(
    "โหมดการทดลอง / โจทย์ปัญหา (6 Scenarios):",
    [
        "Normal Operation (สภาวะการทำงานปกติ)",
        "Case 1: Storm Debris Clogging (พายุพัดขยะอุดตันตะแกรงวิกฤต)",
        "Case 2: Morning Peak & Shock Load (น้ำเสียไหลเข้าพุ่งสูงช่วงเร่งด่วน)",
        "Case 3: High Grit Velocity (ความเร็วรางดักกรวดทรายสูงเกินเกณฑ์)",
        "Case 4: Low Flow & Odor in EQ Tank (น้ำเสียน้อยและเกิดกลิ่นเหม็นในถัง EQ)",
        "Case 5: Clarifier Washout (ตะกอนหลุดล้นออกจากถังตกตะกอน)",
        "Case 6: Combined Crisis (วิกฤตซ้อน: ขยะตัน + น้ำพุ่ง + ทรายหลุด)"
    ]
)

if scenario == "Normal Operation (สภาวะการทำงานปกติ)":
    def_qin, def_bod, def_tss = 200.0, 250.0, 220.0
    def_debris, def_channels, def_qout, def_mixer, def_area = 20, 2, 200.0, True, 220
    case_desc = "🟢 **สภาวะปกติ:** ทดลองปรับค่าพารามิเตอร์แต่ละหน่วยบำบัด สังเกตพฤติกรรมการไหลและการตกตะกอนในภาพจำลองด้านล่าง"
elif "Case 1" in scenario:
    def_qin, def_bod, def_tss = 230.0, 260.0, 240.0
    def_debris, def_channels, def_qout, def_mixer, def_area = 90, 2, 230.0, True, 220
    case_desc = "🔴 **โจทย์ Case 1 (Storm Debris):** เกิดพายุฝนพัดพาเศษกิ่งไม้และถุงพลาสติกมาอุดตันหน้าตะแกรง 90% ทำให้ค่า Headloss พุ่งสูงเสี่ยงน้ำล้นราง! **ภารกิจ:** ลดค่า Headloss ให้ต่ำกว่าหรือเท่ากับ 0.15 m"
elif "Case 2" in scenario:
    def_qin, def_bod, def_tss = 430.0, 490.0, 400.0
    def_debris, def_channels, def_qout, def_mixer, def_area = 25, 3, 410.0, True, 220
    case_desc = "🔴 **โจทย์ Case 2 (Morning Peak):** ช่วง 08:00 น. น้ำเสียจากชุมชนไหลเข้าพุ่งสูง (430 m³/hr) และสกปรกจัด ทำให้ค่า SOR เกินเกณฑ์มาตรฐาน **ภารกิจ:** ใช้ EQ Tank หน่วงน้ำและคุมค่า SOR ให้อยู่ในช่วง 25–40 m³/m²·d โดยที่น้ำไม่ล้นถัง EQ"
elif "Case 3" in scenario:
    def_qin, def_bod, def_tss = 320.0, 250.0, 230.0
    def_debris, def_channels, def_qout, def_mixer, def_area = 20, 1, 300.0, True, 220
    case_desc = "🔴 **โจทย์ Case 3 (High Grit Velocity):** พนักงานเปิดใช้งานรางดักกรวดทรายเพียง 1 ราง ทำให้น้ำไหลเร็วเกินไปจนเม็ดทรายปลิวหลุดไปกัดกร่อนใบพัดปั๊ม **ภารกิจ:** ปรับความเร็วการไหลในรางให้อยู่ในช่วง 0.25–0.35 m/s"
elif "Case 4" in scenario:
    def_qin, def_bod, def_tss = 80.0, 240.0, 210.0
    def_debris, def_channels, def_qout, def_mixer, def_area = 15, 3, 180.0, False, 220
    case_desc = "🔴 **โจทย์ Case 4 (Low Flow & Odor):** ช่วงวันหยุดน้ำเสียไหลเข้าน้อย (80 m³/hr) รางดักกรวดทรายไหลช้าจนอินทรีย์ตกปนทราย ถัง EQ กำลังจะแห้ง และเกิดกลิ่นเหม็นเน่าจากตะกอนนอนก้น **ภารกิจ:** ปรับจำนวนรางดักกรวดทรายให้เหมาะสม เปิดระบบกวนถัง EQ และคุมระดับน้ำใน EQ Tank ให้อยู่ระหว่าง 20%–85%"
elif "Case 5" in scenario:
    def_qin, def_bod, def_tss = 350.0, 280.0, 340.0
    def_debris, def_channels, def_qout, def_mixer, def_area = 20, 2, 350.0, True, 140
    case_desc = "🔴 **โจทย์ Case 5 (Clarifier Washout):** ถังตกตะกอนขั้นต้นมีพื้นที่ผิวเล็กเกินไป (140 m²) เทียบกับอัตราการสูบน้ำเข้า ทำให้ค่า SOR สูงทะลุเกณฑ์และตะกอนลอยหลุดออกทางน้ำทิ้ง **ภารกิจ:** ปรับเพิ่มพื้นที่ผิวถังตกตะกอน (หรือเดินถังสำรองเพิ่ม) และปรับอัตราสูบ Q_out เพื่อให้ค่า SOR อยู่ในช่วง 25–40 m³/m²·d และกำจัด TSS ได้ ≥ 55%"
else:
    def_qin, def_bod, def_tss = 410.0, 450.0, 380.0
    def_debris, def_channels, def_qout, def_mixer, def_area = 85, 1, 400.0, False, 180
    case_desc = "🚨 **โจทย์ Case 6 (วิกฤตซ้อนทั้งระบบ):** เกิดพายุฝนพร้อมช่วงเวลาเร่งด่วน! ขยะอุดตันตะแกรง 85%, รางดักกรวดทรายเปิดแค่ 1 ราง, เครื่องกวนถัง EQ ดับ และถังตกตะกอนรับภาระเกินพิกัด **ภารกิจ:** แก้ไขทุกหน่วยบำบัดให้กลับมาอยู่ในเกณฑ์มาตรฐานพร้อมกันทั้งหมด!"

st.info(case_desc)

st.sidebar.markdown("---")
st.sidebar.header("⚙️ 2. ปรับค่าพารามิเตอร์ (Controls)")

st.sidebar.subheader("🌊 น้ำเสียดิบขาเข้า (Influent)")
q_in = st.sidebar.slider("อัตราการไหลเข้า Q_in (m³/hr)", 50.0, 500.0, def_qin, step=10.0)
bod_in = st.sidebar.slider("ค่า BOD ขาเข้า (mg/L)", 100.0, 600.0, def_bod, step=10.0)
tss_in = st.sidebar.slider("ค่า TSS ขาเข้า (mg/L)", 100.0, 500.0, def_tss, step=10.0)

st.sidebar.subheader("🗑️ หน่วยที่ 1: ตะแกรงดักขยะ (Bar Screen)")
debris_load = st.sidebar.slider("ปริมาณขยะสะสมหน้าตะแกรง (% Clogging)", 0, 100, def_debris, step=5)
rake_active = st.sidebar.checkbox("เปิดเครื่องกวาดขยะอัตโนมัติ (Mechanical Rake)", value=False)
if rake_active:
    debris_load = max(8, debris_load - 68)

st.sidebar.subheader("🪨 หน่วยที่ 2: รางดักกรวดทราย (Grit Chamber)")
active_channels = st.sidebar.radio("จำนวนรางเปิดใช้งาน (Active Channels)", [1, 2, 3], index=def_channels - 1, horizontal=True)
channel_width = 0.8
water_depth = 0.6

st.sidebar.subheader("⚖️ หน่วยที่ 3: ถังปรับเสถียร (EQ Tank)")
eq_volume = st.sidebar.number_input("ปริมาตรถัง EQ (m³)", min_value=200, max_value=2000, value=600, step=50)
q_out_eq = st.sidebar.slider("อัตราสูบออกจาก EQ Tank Q_out (m³/hr)", 50.0, 450.0, def_qout, step=10.0)
eq_mixer = st.sidebar.checkbox("เปิดระบบกวน/เติมอากาศป้องกันตะกอนนอนก้น (Mixer/Air)", value=def_mixer)

st.sidebar.subheader("🧪 หน่วยที่ 4: ถังตกตะกอนขั้นต้น (Primary Clarifier)")
clarifier_area = st.sidebar.number_input("พื้นที่ผิวถังตกตะกอน (m²)", min_value=100, max_value=600, value=def_area, step=20)
clarifier_depth = 3.5

# ==========================================
# 3. ส่วนคำนวณทางวิศวกรรม (Engineering Model)
# ==========================================
headloss = 0.03 + (debris_load / 100.0) ** 2 * 0.55 * (q_in / 200.0)
screen_status = "✅ ปกติ (Normal)" if headloss <= 0.15 else ("⚠️ เฝ้าระวัง (Warning)" if headloss <= 0.30 else "🚨 วิกฤต/เสี่ยงล้น (Critical)")

q_m3s = q_in / 3600.0
total_area_grit = active_channels * channel_width * water_depth
v_grit = q_m3s / total_area_grit

if 0.25 <= v_grit <= 0.35:
    grit_eff = 95.0
    grit_status = "✅ เหมาะสม (0.25–0.35 m/s)"
elif v_grit < 0.25:
    grit_eff = 98.0
    grit_status = "⚠️ ช้าเกินไป (อินทรีย์ตกปนทราย)"
else:
    grit_eff = max(30.0, 95.0 - (v_grit - 0.35) * 200)
    grit_status = "🚨 เร็วเกินไป (ทรายหลุดรอด)"

net_flow = q_in - q_out_eq
initial_vol = eq_volume * 0.50
current_vol = float(np.clip(initial_vol + net_flow * 2.0, 0, eq_volume))
eq_level_pct = (current_vol / eq_volume) * 100.0

dampening_factor = 0.65 if eq_level_pct < 95 else 0.10
bod_after_eq = bod_in * (1 - dampening_factor * 0.25) if bod_in > 250 else bod_in
tss_after_eq = tss_in * (1 - dampening_factor * 0.20) if tss_in > 220 else tss_in
if not eq_mixer:
    tss_after_eq *= 0.85

if eq_level_pct >= 95:
    eq_status = "🚨 น้ำล้นถัง EQ (Overflow!)"
elif eq_level_pct <= 15:
    eq_status = "⚠️ น้ำแห้งถัง (Low Level)"
elif not eq_mixer:
    eq_status = "⚠️ ปิดเครื่องกวน (ตะกอนเน่าก้นถัง)"
else:
    eq_status = "✅ สมดุล (Balanced)"

q_out_day = q_out_eq * 24.0
sor = q_out_day / clarifier_area
clarifier_vol = clarifier_area * clarifier_depth
hrt = clarifier_vol / q_out_eq

if sor <= 30:
    tss_removal = 62.0
    bod_removal = 35.0
elif sor <= 45:
    tss_removal = 62.0 - (sor - 30) * 0.8
    bod_removal = 35.0 - (sor - 30) * 0.5
else:
    tss_removal = max(20.0, 50.0 - (sor - 45) * 1.2)
    bod_removal = max(10.0, 27.5 - (sor - 45) * 0.7)

tss_eff = tss_after_eq * (1 - tss_removal / 100.0)
bod_eff = bod_after_eq * (1 - bod_removal / 100.0)

if 25 <= sor <= 40:
    clarifier_status = "✅ ได้มาตรฐาน (25–40 m³/m²·d)"
elif sor < 25:
    clarifier_status = "⚠️ กักนานเกิน (ตะกอนลอย)"
else:
    clarifier_status = "🚨 ล้นผิวสูง (ตะกอนหลุด)"

# ==========================================
# 4. ตรวจคำตอบ Case Study (Verification)
# ==========================================
def verify_case_study():
    if "Case 1" in scenario:
        if headloss <= 0.15:
            st.success("🎉 **แก้ปัญหา Case 1 สำเร็จ (Passed):** ค่า Headloss ลดลงเหลือ ≤ 0.15 m ป้องกันน้ำล้นรางสำเร็จ!")
        else:
            st.error(f"❌ **ยังไม่ผ่านเกณฑ์ Case 1:** Headloss ปัจจุบันคือ {headloss:.2f} m (ต้องทำให้ ≤ 0.15 m โดยเปิดเครื่องกวาดขยะ)")
    elif "Case 2" in scenario:
        if 25 <= sor <= 40 and eq_level_pct < 95:
            st.success(f"🎉 **แก้ปัญหา Case 2 สำเร็จ (Passed):** คุมค่า SOR อยู่ที่ {sor:.1f} m³/m²·d และระดับน้ำ EQ Tank ({eq_level_pct:.0f}%) ไม่ล้นถัง!")
        else:
            st.error(f"❌ **ยังไม่ผ่านเกณฑ์ Case 2:** SOR = {sor:.1f} m³/m²·d, EQ Level = {eq_level_pct:.0f}% (ต้องลด Q_out เพื่อคุม SOR ให้อยู่ในช่วง 25–40 โดยไม่ให้ถัง EQ ล้น)")
    elif "Case 3" in scenario:
        if 0.25 <= v_grit <= 0.35:
            st.success(f"🎉 **แก้ปัญหา Case 3 สำเร็จ (Passed):** ความเร็วการไหลอยู่ที่ {v_grit:.2f} m/s ดักกรวดทรายได้เต็มประสิทธิภาพ!")
        else:
            st.error(f"❌ **ยังไม่ผ่านเกณฑ์ Case 3:** ความเร็วการไหลปัจจุบันคือ {v_grit:.2f} m/s (ต้องปรับจำนวนรางเปิดใช้งานให้อยู่ในช่วง 0.25–0.35 m/s)")
    elif "Case 4" in scenario:
        ok_grit = 0.20 <= v_grit <= 0.35
        ok_eq = eq_mixer and (20 <= eq_level_pct <= 85)
        if ok_grit and ok_eq:
            st.success(f"🎉 **แก้ปัญหา Case 4 สำเร็จ (Passed):** ปรับรางดักกรวดทราย เปิดเครื่องกวนป้องกันกลิ่น และรักษาระดับน้ำ EQ Tank ที่ {eq_level_pct:.0f}% สำเร็จ!")
        else:
