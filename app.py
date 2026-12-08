import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="Physical Wastewater Treatment Virtual Lab", page_icon="💧", layout="wide")

if "lab_records" not in st.session_state:
    st.session_state.lab_records = []

st.title("💧 ห้องปฏิบัติการจำลอง: ระบบบำบัดน้ำเสียทางกายภาพ")
st.markdown("**Physical Wastewater Treatment Virtual Lab** — *Bar Screen • Grit Chamber • EQ Tank • Primary Sedimentation Tank*")

# ==========================================
# 1. แถบควบคุมด้านซ้าย (Sidebar Controls)
# ==========================================
st.sidebar.header("👤 ข้อมูลนักศึกษา (Student Info)")
student_name = st.sidebar.text_input("ชื่อ-นามสกุล (Name)", placeholder="เช่น นายสมชาย ใจดี")
student_id = st.sidebar.text_input("รหัสนักศึกษา (Student ID)", placeholder="เช่น 66010123")

st.sidebar.markdown("---")
st.sidebar.header("🎯 1. เลือกสถานการณ์ (Case Study)")

CASES = {
    "Normal Operation (สภาวะการทำงานปกติ)": (200.0, 250.0, 220.0, 20, 2, 200.0, True, 220, "🟢 **สภาวะปกติ:** ทดลองปรับค่าพารามิเตอร์แต่ละหน่วยบำบัด สังเกตระดับน้ำและการตกตะกอนในภาพตัดขวางด้านล่าง"),
    "Case 1: Storm Debris Clogging (พายุพัดขยะอุดตันตะแกรงวิกฤต)": (230.0, 260.0, 240.0, 90, 2, 230.0, True, 220, "🔴 **โจทย์ Case 1:** พายุพัดขยะอุดตันหน้าตะแกรง 90% ทำให้ค่า Headloss พุ่งสูงเสี่ยงน้ำล้นราง! **ภารกิจ:** ลดค่า Headloss ให้ ≤ 0.15 m"),
    "Case 2: Morning Peak & Shock Load (น้ำเสียไหลเข้าพุ่งสูงช่วงเร่งด่วน)": (430.0, 490.0, 400.0, 25, 3, 410.0, True, 220, "🔴 **โจทย์ Case 2:** ช่วงเร่งด่วนน้ำเสียไหลเข้า 430 m³/hr ทำให้ค่า SOR เกินมาตรฐาน **ภารกิจ:** ใช้ EQ Tank หน่วงน้ำและคุมค่า SOR ให้อยู่ในช่วง 25–40 m³/m²·d โดยที่น้ำไม่ล้นถัง EQ"),
    "Case 3: High Grit Velocity (ความเร็วรางดักกรวดทรายสูงเกินเกณฑ์)": (320.0, 250.0, 230.0, 20, 1, 300.0, True, 220, "🔴 **โจทย์ Case 3:** เปิดใช้งานรางดักกรวดทรายเพียง 1 ราง ทำให้น้ำไหลเร็วเกินไปจนเม็ดทรายปลิวหลุด **ภารกิจ:** ปรับความเร็วการไหลในรางให้อยู่ในช่วง 0.25–0.35 m/s"),
    "Case 4: Low Flow & Odor in EQ Tank (น้ำเสียน้อยและเกิดกลิ่นเหม็นในถัง EQ)": (80.0, 240.0, 210.0, 15, 3, 180.0, False, 220, "🔴 **โจทย์ Case 4:** ช่วงวันหยุดน้ำเสียน้อย (80 m³/hr) รางทรายไหลช้า ถัง EQ กำลังจะแห้งและเกิดกลิ่นเหม็น **ภารกิจ:** ปรับรางดักกรวดทราย เปิดเครื่องกวน EQ และคุมระดับน้ำ EQ ให้อยู่ระหว่าง 20%–85%"),
    "Case 5: Clarifier Washout (ตะกอนหลุดล้นออกจากถังตกตะกอน)": (350.0, 280.0, 340.0, 20, 2, 350.0, True, 140, "🔴 **โจทย์ Case 5:** ถังตกตะกอนมีพื้นที่ผิวเล็กเกินไป (140 m²) ทำให้ค่า SOR สูงและตะกอนลอยหลุดออก **ภารกิจ:** เพิ่มพื้นที่ผิวถังตกตะกอนหรือปรับ Q_out ให้ SOR อยู่ในช่วง 25–40 m³/m²·d และกำจัด TSS ≥ 55%"),
    "Case 6: Combined Crisis (วิกฤตซ้อน: ขยะตัน + น้ำพุ่ง + ทรายหลุด)": (410.0, 450.0, 380.0, 85, 1, 400.0, False, 180, "🚨 **โจทย์ Case 6 (วิกฤตซ้อนทั้งระบบ):** ขยะอุดตัน 85%, รางทรายเปิด 1 ราง, เครื่องกวน EQ ดับ และถังตกตะกอนรับภาระเกินพิกัด **ภารกิจ:** แก้ไขทุกหน่วยบำบัดให้ผ่านเกณฑ์พร้อมกันทั้งหมด!")
}

scenario = st.sidebar.selectbox("โหมดการทดลอง / โจทย์ปัญหา:", list(CASES.keys()))
def_qin, def_bod, def_tss, def_debris, def_channels, def_qout, def_mixer, def_area, case_desc = CASES[scenario]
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

st.sidebar.subheader("⚖️ หน่วยที่ 3: ถังปรับเสถียร (EQ Tank)")
eq_volume = st.sidebar.number_input("ปริมาตรถัง EQ (m³)", min_value=200, max_value=2000, value=600, step=50)
q_out_eq = st.sidebar.slider("อัตราสูบออกจาก EQ Tank Q_out (m³/hr)", 50.0, 450.0, def_qout, step=10.0)
eq_mixer = st.sidebar.checkbox("เปิดระบบกวน/เติมอากาศป้องกันตะกอนนอนก้น (Mixer/Air)", value=def_mixer)

st.sidebar.subheader("🧪 หน่วยที่ 4: ถังตกตะกอนขั้นต้น (Primary Clarifier)")
clarifier_area = st.sidebar.number_input("พื้นที่ผิวถังตกตะกอน (m²)", min_value=100, max_value=600, value=def_area, step=20)

# ==========================================
# 2. ส่วนคำนวณทางวิศวกรรม (Engineering Model)
# ==========================================
headloss = 0.03 + (debris_load / 100.0) ** 2 * 0.55 * (q_in / 200.0)
screen_status = "✅ ปกติ (Normal)" if headloss <= 0.15 else ("⚠️ เฝ้าระวัง (Warning)" if headloss <= 0.30 else "🚨 วิกฤต/เสี่ยงล้น (Critical)")

v_grit = (q_in / 3600.0) / (active_channels * 0.8 * 0.6)
if 0.25 <= v_grit <= 0.35:
    grit_eff, grit_status = 95.0, "✅ เหมาะสม (0.25–0.35 m/s)"
elif v_grit < 0.25:
    grit_eff, grit_status = 98.0, "⚠️ ช้าเกินไป (อินทรีย์ตกปนทราย)"
else:
    grit_eff, grit_status = max(30.0, 95.0 - (v_grit - 0.35) * 200), "🚨 เร็วเกินไป (ทรายหลุดรอด)"

current_vol = float(np.clip(eq_volume * 0.50 + (q_in - q_out_eq) * 2.0, 0, eq_volume))
eq_level_pct = (current_vol / eq_volume) * 100.0
dampening = 0.65 if eq_level_pct < 95 else 0.10
bod_after_eq = bod_in * (1 - dampening * 0.25) if bod_in > 250 else bod_in
tss_after_eq = (tss_in * (1 - dampening * 0.20) if tss_in > 220 else tss_in) * (1.0 if eq_mixer else 0.85)

if eq_level_pct >= 95:
    eq_status = "🚨 น้ำล้นถัง EQ (Overflow!)"
elif eq_level_pct <= 15:
    eq_status = "⚠️ น้ำแห้งถัง (Low Level)"
elif not eq_mixer:
    eq_status = "⚠️ ปิดเครื่องกวน (ตะกอนเน่าก้นถัง)"
else:
    eq_status = "✅ สมดุล (Balanced)"

sor = (q_out_eq * 24.0) / clarifier_area
hrt = (clarifier_area * 3.5) / q_out_eq
if sor <= 30:
    tss_removal, bod_removal = 62.0, 35.0
elif sor <= 45:
    tss_removal, bod_removal = 62.0 - (sor - 30) * 0.8, 35.0 - (sor - 30) * 0.5
else:
    tss_removal, bod_removal = max(20.0, 50.0 - (sor - 45) * 1.2), max(10.0, 27.5 - (sor - 45) * 0.7)

tss_eff = tss_after_eq * (1 - tss_removal / 100.0)
bod_eff = bod_after_eq * (1 - bod_removal / 100.0)
clarifier_status = "✅ ได้มาตรฐาน (25–40 m³/m²·d)" if 25 <= sor <= 40 else ("⚠️ กักนานเกิน (ตะกอนลอย)" if sor < 25 else "🚨 ล้นผิวสูง (ตะกอนหลุด)")

# ==========================================
# 3. ตรวจคำตอบ Case Study (Verification)
# ==========================================
if scenario != "Normal Operation (สภาวะการทำงานปกติ)":
    checks = {
        "Case 1": (headloss <= 0.15, f"Headloss = {headloss:.2f} m (ต้อง ≤ 0.15 m)"),
        "Case 2": (25 <= sor <= 40 and eq_level_pct < 95, f"SOR = {sor:.1f} m³/m²·d, EQ Level = {eq_level_pct:.0f}% (ต้องคุม SOR 25–40 และไม่ล้นถัง)"),
        "Case 3": (0.25 <= v_grit <= 0.35, f"Velocity = {v_grit:.2f} m/s (ต้องอยู่ในช่วง 0.25–0.35 m/s)"),
        "Case 4": ((0.20 <= v_grit <= 0.35) and eq_mixer and (20 <= eq_level_pct <= 85), f"Vel = {v_grit:.2f} m/s, Mixer = {eq_mixer}, EQ Level = {eq_level_pct:.0f}%"),
        "Case 5": ((25 <= sor <= 40) and (tss_removal >= 55.0), f"SOR = {sor:.1f} m³/m²·d, TSS Removal = {tss_removal:.1f}% (ต้อง SOR 25–40 และ TSS ≥ 55%)"),
        "Case 6": (headloss <= 0.15 and (0.25 <= v_grit <= 0.35) and eq_mixer and (15 < eq_level_pct < 95) and (25 <= sor <= 40), "ต้องแก้ไขให้ผ่านเกณฑ์พร้อมกันทั้ง 4 หน่วยบำบัด")
    }
    for key, (passed, msg) in checks.items():
        if key in scenario:
            if passed:
                st.success(f"🎉 **แก้ปัญหา {key} สำเร็จ (Passed)!** ระบบทำงานได้ตามเกณฑ์มาตรฐาน ({msg})")
            else:
                st.error(f"❌ **ยังไม่ผ่านเกณฑ์ {key}:** {msg}")

# ==========================================
# 4. ภาพจำลองแผนผังตัดขวางสมจริง (Plotly Cross-Section)
# ==========================================
st.subheader("🎥 แผนผังจำลองระดับน้ำและกระบวนการบำบัดแบบตัดขวาง (Process Cross-Section)")

fig = go.Figure()

# พื้นหลังและระดับน้ำ 1. Bar Screen
up_h = min(2.8, 1.5 + headloss * 3.0)
fig.add_shape(type="rect", x0=0.5, y0=0.2, x1=1.5, y1=up_h, fillcolor="rgba(120, 72, 48, 0.85)", line=dict(width=0))
fig.add_shape(type="rect", x0=1.5, y0=0.2, x1=2.2, y1=1.5, fillcolor="rgba(135, 85, 58, 0.80)", line=dict(width=0))
fig.add_shape(type="rect", x0=0.5, y0=0.2, x1=2.2, y1=3.0, line=dict(color="#64748b", width=3))
fig.add_shape(type="line", x0=1.45, y0=0.2, x1=1.6, y1=2.9, line=dict(color="#e2e8f0", width=4, dash="dot"))

# ระดับน้ำ 2. Grit Chamber
fig.add_shape(type="rect", x0=2.8, y0=0.4, x1=4.8, y1=1.6, fillcolor="rgba(145, 98, 68, 0.80)", line=dict(width=0))
fig.add_shape(type="rect", x0=2.8, y0=0.2, x1=4.8, y1=0.4, fillcolor="#eab308", line=dict(width=0))
fig.add_shape(type="rect", x0=2.8, y0=0.2, x1=4.8, y1=2.2, line=dict(color="#64748b", width=3))

# ระดับน้ำ 3. EQ Tank
eq_h = 0.2 + (eq_level_pct / 100.0) * 2.8
eq_col = "rgba(220, 38, 38, 0.75)" if eq_level_pct >= 95 else "rgba(130, 92, 70, 0.85)"
fig.add_shape(type="rect", x0=5.4, y0=0.2, x1=7.4, y1=eq_h, fillcolor=eq_col, line=dict(width=0))
if not eq_mixer:
    fig.add_shape(type="rect", x0=5.4, y0=0.2, x1=7.4, y1=0.45, fillcolor="#451a03", line=dict(width=0))
fig.add_shape(type="rect", x0=5.4, y0=0.2, x1=7.4, y1=3.0, line=dict(color="#64748b", width=3))

# ระดับน้ำ 4. Primary Clarifier
clarity = max(0.30, 0.85 - (tss_removal / 100.0) * 0.65)
fig.add_shape(type="rect", x0=8.0, y0=0.5, x1=10.5, y1=2.6, fillcolor=f"rgba(37, 130, 180, {clarity})", line=dict(width=0))
fig.add_shape(type="rect", x0=8.0, y0=0.2, x1=10.5, y1=0.5, fillcolor="#451a03", line=dict(width=0))
fig.add_shape(type="rect", x0=8.0, y0=2.52, x1=10.2, y1=2.6, fillcolor="#a3e635", line=dict(width=0))
