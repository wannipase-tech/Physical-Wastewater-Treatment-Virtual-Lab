import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

st.set_page_config(page_title="Physical Wastewater Treatment Virtual Lab", page_icon="💧", layout="wide")
if "lab_records" not in st.session_state:
    st.session_state.lab_records = []

st.title("💧 ห้องปฏิบัติการจำลอง: ระบบบำบัดน้ำเสียทางกายภาพ")
st.markdown("**Physical Wastewater Treatment Virtual Lab** — *Bar Screen • Grit Chamber • EQ Tank • Primary Clarifier*")

st.sidebar.header("👤 ข้อมูลนักศึกษา (Student Info)")
student_name = st.sidebar.text_input("ชื่อ-นามสกุล (Name)", placeholder="เช่น นายสมชาย ใจดี")
student_id = st.sidebar.text_input("รหัสนักศึกษา (Student ID)", placeholder="เช่น 66010123")

st.sidebar.markdown("---")
st.sidebar.header("🎯 1. เลือกสถานการณ์ (Case Study)")

CASES = {
    "Normal Operation (สภาวะปกติ)": (200.0, 250.0, 220.0, 20, 2, 200.0, True, 220, "🟢 **สภาวะปกติ:** ทดลองปรับค่าพารามิเตอร์แต่ละหน่วยบำบัด สังเกตระดับน้ำและการตกตะกอน"),
    "Case 1: Storm Debris Clogging (ตะแกรงอุดตัน)": (230.0, 260.0, 240.0, 90, 2, 230.0, True, 220, "🔴 **โจทย์ Case 1:** ขยะอุดตันหน้าตะแกรง 90% ค่า Headloss พุ่งสูง! **ภารกิจ:** ลดค่า Headloss ให้ ≤ 0.15 m"),
    "Case 2: Morning Peak Flow (น้ำเสียไหลเข้าพุ่งสูง)": (430.0, 490.0, 400.0, 25, 3, 410.0, True, 220, "🔴 **โจทย์ Case 2:** น้ำเสียไหลเข้า 430 m³/hr ทำให้ค่า SOR เกินเกณฑ์ **ภารกิจ:** ใช้ EQ Tank หน่วงน้ำและคุม SOR 25–40 m³/m²·d โดยไม่ล้นถัง"),
    "Case 3: High Grit Velocity (รางดักกรวดทรายไหลเร็ว)": (320.0, 250.0, 230.0, 20, 1, 300.0, True, 220, "🔴 **โจทย์ Case 3:** เปิดใช้งานรางดักกรวดทรายแค่ 1 ราง น้ำไหลเร็วเกินไป! **ภารกิจ:** ปรับความเร็วในรางให้อยู่ในช่วง 0.25–0.35 m/s"),
    "Case 4: Low Flow & Odor (น้ำน้อยและเกิดกลิ่นเหม็น)": (80.0, 240.0, 210.0, 15, 3, 180.0, False, 220, "🔴 **โจทย์ Case 4:** น้ำไหลเข้า 80 m³/hr รางทรายไหลช้า ถัง EQ จะแห้งและเหม็น **ภารกิจ:** ปรับรางทราย เปิดเครื่องกวน EQ และคุมระดับน้ำ EQ 20%–85%"),
    "Case 5: Clarifier Washout (ตะกอนหลุดล้นถัง)": (350.0, 280.0, 340.0, 20, 2, 350.0, True, 140, "🔴 **โจทย์ Case 5:** พื้นที่ผิวถังตกตะกอนเล็กเกินไป (140 m²) ทำให้ค่า SOR สูง **ภารกิจ:** เพิ่มพื้นที่ผิวถังหรือปรับ Q_out ให้ SOR 25–40 และกำจัด TSS ≥ 55%"),
    "Case 6: Combined Crisis (วิกฤตซ้อนทั้งระบบ)": (410.0, 450.0, 380.0, 85, 1, 400.0, False, 180, "🚨 **โจทย์ Case 6:** ขยะตัน 85%, รางทรายเปิด 1 ราง, เครื่องกวน EQ ดับ และถังตกตะกอนล้น **ภารกิจ:** แก้ไขทุกหน่วยบำบัดให้ผ่านเกณฑ์พร้อมกัน!")
}

scenario = st.sidebar.selectbox("โหมดการทดลอง / โจทย์ปัญหา:", list(CASES.keys()))
def_qin, def_bod, def_tss, def_debris, def_channels, def_qout, def_mixer, def_area, case_desc = CASES[scenario]
st.info(case_desc)
st.sidebar.markdown("---")
st.sidebar.header("⚙️ 2. ปรับค่าพารามิเตอร์ (Controls)")
q_in = st.sidebar.slider("อัตราการไหลเข้า Q_in (m³/hr)", 50.0, 500.0, def_qin, step=10.0)
bod_in = st.sidebar.slider("ค่า BOD ขาเข้า (mg/L)", 100.0, 600.0, def_bod, step=10.0)
tss_in = st.sidebar.slider("ค่า TSS ขาเข้า (mg/L)", 100.0, 500.0, def_tss, step=10.0)

debris_load = st.sidebar.slider("1. ปริมาณขยะหน้าตะแกรง (% Clogging)", 0, 100, def_debris, step=5)
if st.sidebar.checkbox("เปิดเครื่องกวาดขยะ (Mechanical Rake)", value=False):
    debris_load = max(8, debris_load - 68)

active_channels = st.sidebar.radio("2. จำนวนรางดักกรวดทราย (Channels)", [1, 2, 3], index=def_channels - 1, horizontal=True)
eq_volume = st.sidebar.number_input("3. ปริมาตรถัง EQ (m³)", min_value=200, max_value=2000, value=600, step=50)
q_out_eq = st.sidebar.slider("อัตราสูบออกจาก EQ Tank Q_out (m³/hr)", 50.0, 450.0, def_qout, step=10.0)
eq_mixer = st.sidebar.checkbox("เปิดระบบกวน/เติมอากาศถัง EQ (Mixer/Air)", value=def_mixer)
clarifier_area = st.sidebar.number_input("4. พื้นที่ผิวถังตกตะกอน (m²)", min_value=100, max_value=600, value=def_area, step=20)

headloss = 0.03 + (debris_load / 100.0) ** 2 * 0.55 * (q_in / 200.0)
v_grit = (q_in / 3600.0) / (active_channels * 0.8 * 0.6)
grit_eff = 95.0 if 0.25 <= v_grit <= 0.35 else (98.0 if v_grit < 0.25 else max(30.0, 95.0 - (v_grit - 0.35) * 200))

eq_level_pct = float(np.clip(eq_volume * 0.50 + (q_in - q_out_eq) * 2.0, 0, eq_volume)) / eq_volume * 100.0
damp = 0.65 if eq_level_pct < 95 else 0.10
bod_after_eq = bod_in * (1 - damp * 0.25) if bod_in > 250 else bod_in
tss_after_eq = (tss_in * (1 - damp * 0.20) if tss_in > 220 else tss_in) * (1.0 if eq_mixer else 0.85)

sor = (q_out_eq * 24.0) / clarifier_area
tss_removal = 62.0 if sor <= 30 else (62.0 - (sor - 30) * 0.8 if sor <= 45 else max(20.0, 50.0 - (sor - 45) * 1.2))
bod_removal = 35.0 if sor <= 30 else (35.0 - (sor - 30) * 0.5 if sor <= 45 else max(10.0, 27.5 - (sor - 45) * 0.7))
tss_eff = tss_after_eq * (1 - tss_removal / 100.0)
bod_eff = bod_after_eq * (1 - bod_removal / 100.0)
if "Case 1" in scenario:
    if headloss <= 0.15:
        st.success("🎉 ผ่านเกณฑ์ Case 1!")
    else:
        st.error(f"❌ ยังไม่ผ่าน: Headloss = {headloss:.2f} m (ต้อง ≤ 0.15 m)")
elif "Case 2" in scenario:
    if 25 <= sor <= 40 and eq_level_pct < 95:
        st.success("🎉 ผ่านเกณฑ์ Case 2!")
    else:
        st.error(f"❌ ยังไม่ผ่าน: SOR = {sor:.1f}, EQ Level = {eq_level_pct:.0f}%")
elif "Case 3" in scenario:
    if 0.25 <= v_grit <= 0.35:
        st.success("🎉 ผ่านเกณฑ์ Case 3!")
    else:
        st.error(f"❌ ยังไม่ผ่าน: Vel = {v_grit:.2f} m/s (ต้อง 0.25–0.35 m/s)")
elif "Case 4" in scenario:
    if 0.20 <= v_grit <= 0.35 and eq_mixer and 20 <= eq_level_pct <= 85:
        st.success("🎉 ผ่านเกณฑ์ Case 4!")
    else:
        st.error("❌ ยังไม่ผ่าน: เช็กความเร็วทราย เครื่องกวน EQ และระดับน้ำ 20–85%")
elif "Case 5" in scenario:
    if 25 <= sor <= 40 and tss_removal >= 55.0:
        st.success("🎉 ผ่านเกณฑ์ Case 5!")
    else:
        st.error(f"❌ ยังไม่ผ่าน: SOR = {sor:.1f}, TSS Removal = {tss_removal:.1f}%")
elif "Case 6" in scenario:
    ok_all = (headloss <= 0.15) and (0.25 <= v_grit <= 0.35) and eq_mixer and (15 < eq_level_pct < 95) and (25 <= sor <= 40)
    if ok_all:
        st.success("🏆 ผ่านเกณฑ์ Case 6 ครบทุกจุด!")
    else:
        st.warning("⚠️ ยังแก้ไขไม่ครบทั้ง 4 หน่วยบำบัด")

st.subheader("🎥 แผนผังจำลองระดับน้ำและการบำบัดแบบตัดขวาง (Process Cross-Section)")
up_h, eq_h = min(2.8, 1.5 + headloss * 3.0), 0.2 + (eq_level_pct / 100.0) * 2.8
tanks = pd.DataFrame({
    "x": [0.5, 1.5, 2.8, 2.8, 5.4, 8.0, 8.0, 8.0], "x2": [1.5, 2.2, 4.8, 4.8, 7.4, 10.5, 10.5, 10.2],
    "y": [0.2, 0.2, 0.4, 0.2, 0.2, 0.5, 0.2, 2.52], "y2": [up_h, 1.5, 1.6, 0.4, eq_h, 2.52, 0.5, 2.6],
    "part": ["น้ำหน้าตะแกรง", "น้ำหลังตะแกรง", "น้ำในรางทราย", "ชั้นทรายก้นราง", "น้ำในถัง EQ", "น้ำใสตกตะกอน", "ชั้นตะกอนดิบ", "ชั้นไขมันลอยผิว"]
})
walls = pd.DataFrame({"x": [0.5, 2.8, 5.4, 8.0], "x2": [2.2, 4.8, 7.4, 10.5], "y": [0.2, 0.2, 0.2, 0.2], "y2": [3.0, 2.2, 3.0, 2.8]})
txt_df = pd.DataFrame({"lx": [1.35, 3.80, 6.40, 9.25], "ly": [3.2, 2.4, 3.2, 3.0], "txt": [f"1. Bar Screen (ΔH={headloss:.2f}m)", f"2. Grit ({active_channels} ราง | {v_grit:.2f}m/s)", f"3. EQ Tank ({eq_level_pct:.0f}%)", f"4. Clarifier (SOR={sor:.1f})"]})
np.random.seed(42)
n_deb = max(3, int(debris_load / 6))
pts_x = list(np.random.uniform(1.2, 1.48, n_deb)) + list(np.random.uniform(2.9, 4.7, 20)) + list(np.random.uniform(8.2, 10.3, 25))
pts_y = list(np.random.uniform(0.3, up_h - 0.1, n_deb)) + list(np.random.uniform(0.45, 1.4 if v_grit > 0.35 else 0.75, 20)) + list(np.random.uniform(0.6, 2.4 if sor > 40 else 1.3, 25))
pts_t = ["ขยะ (Debris)"] * n_deb + ["ทราย (Grit)"] * 20 + ["ตะกอน (TSS)"] * 25
if eq_mixer and eq_h > 0.5:
    pts_x += list(np.random.uniform(5.55, 7.25, 20))
    pts_y += list(np.random.uniform(0.35, eq_h - 0.1, 20))
    pts_t += ["ฟองอากาศ (Air)"] * 20
pts = pd.DataFrame({"px": pts_x, "py": pts_y, "type": pts_t})

c_water = alt.Chart(tanks).mark_rect(opacity=0.85).encode(x=alt.X("x:Q", axis=None), x2="x2:Q", y=alt.Y("y:Q", axis=None), y2="y2:Q", color=alt.Color("part:N", legend=alt.Legend(orient="bottom", title="ส่วนประกอบ")))
c_wall = alt.Chart(walls).mark_rect(fillOpacity=0, stroke="#94a3b8", strokeWidth=3).encode(x="x:Q", x2="x2:Q", y="y:Q", y2="y2:Q")
c_pts = alt.Chart(pts).mark_circle(size=70).encode(x="px:Q", y="py:Q", color=alt.Color("type:N", legend=alt.Legend(orient="bottom", title="อนุภาค")))
c_txt = alt.Chart(txt_df).mark_text(color="#f8fafc", fontSize=12, fontWeight="bold").encode(x="lx:Q", y="ly:Q", text="txt:N")
st.altair_chart((c_water + c_wall + c_pts + c_txt).properties(height=340), use_container_width=True)

c1, c2, c3, c4 = st.columns(4)
c1.metric("1. Bar Screen Headloss", f"{headloss:.2f} m", f"Clogging {debris_load}%", delta_color="inverse")
c2.metric("2. Grit Velocity", f"{v_grit:.2f} m/s", f"Removal {grit_eff:.0f}%")
c3.metric("3. EQ Tank Level", f"{eq_level_pct:.0f} %", f"Q_out {q_out_eq:.0f} m³/hr")
c4.metric("4. Clarifier SOR", f"{sor:.1f} m³/m²·d", f"TSS -{tss_removal:.0f}% | BOD -{bod_removal:.0f}%")

left_col, right_col = st.columns([2, 1])
with left_col:
    st.subheader("📈 กราฟการหน่วงอัตราการไหลของ EQ Tank (24-Hour Hydrograph)")
    hrs = np.arange(0, 24)
    pat = 0.7 + 0.4 * np.sin((hrs - 7) * np.pi / 12) + 0.2 * np.cos((hrs - 18) * np.pi / 6)
    st.line_chart(pd.DataFrame({"Hour": hrs, "Influent Q_in": q_in * pat, "EQ Outflow Q_out": np.full(24, q_out_eq)}).set_index("Hour"))

with right_col:
    st.subheader("💧 คุณภาพน้ำขาออก (Effluent)")
    st.metric("Effluent BOD", f"{bod_eff:.1f} mg/L", f"-{bod_removal:.0f}%")
    st.metric("Effluent TSS", f"{tss_eff:.1f} mg/L", f"-{tss_removal:.0f}%")
    st.caption("เกณฑ์มาตรฐาน: Headloss ≤ 0.15 m | Grit Vel 0.25–0.35 m/s | SOR 25–40 m³/m²·d")

st.subheader("📝 ตารางบันทึกผลการทดลอง (Lab Data Sheet)")
if st.button("➕ บันทึกค่าการทดลองนี้", type="primary"):
    row = (len(st.session_state.lab_records) + 1, student_id or "-", student_name or "-", scenario.partition(" (")[0], q_in, round(headloss, 2), round(v_grit, 2), q_out_eq, round(eq_level_pct, 1), round(sor, 1), round(tss_eff, 1), round(bod_eff, 1))
    st.session_state.lab_records.append(row)

if st.session_state.lab_records:
    cols = ["Run", "ID", "Name", "Case", "Q_in", "Headloss(m)", "Vel(m/s)", "Q_out", "EQ(%)", "SOR", "Eff_TSS", "Eff_BOD"]
    df_rec = pd.DataFrame(st.session_state.lab_records, columns=cols)
    st.dataframe(df_rec, use_container_width=True)
    st.download_button("📥 ดาวน์โหลดผลแล็บ (CSV)", df_rec.to_csv(index=False).encode("utf-8-sig"), f"lab_{student_id or 'student'}.csv", "text/csv")
