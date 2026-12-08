import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np

st.set_page_config(page_title="Physical Wastewater Virtual Lab", page_icon="💧", layout="wide")
st.markdown("<style>.block-container{padding-top:3.5rem;padding-bottom:0.5rem;} div[data-testid='stMetricValue']{font-size:1.25rem;}</style>", unsafe_allow_html=True)


if "lab_records" not in st.session_state:
    st.session_state.lab_records = []

CASES = {
    "Normal Operation (สภาวะปกติ)": (200.0, 250.0, 220.0, 20, 2, 200.0, True, 220, "🟢 **สภาวะปกติ:** ปรับค่าพารามิเตอร์แต่ละหน่วยบำบัดเพื่อสังเกตการไหลและการตกตะกอน"),
    "Case 1: Storm Debris (ตะแกรงอุดตัน)": (230.0, 260.0, 240.0, 90, 2, 230.0, True, 220, "🔴 **โจทย์ Case 1:** ขยะอุดตันตะแกรง 90% น้ำเอ่อสูง! **ภารกิจ:** ลด Headloss ให้ ≤ 0.15 m"),
    "Case 2: Morning Peak (น้ำเสียพุ่งสูง)": (430.0, 490.0, 400.0, 25, 3, 410.0, True, 220, "🔴 **โจทย์ Case 2:** น้ำไหลเข้า 430 m³/hr ค่า SOR เกินเกณฑ์ **ภารกิจ:** ใช้ EQ Tank หน่วงน้ำคุม SOR 25–40 โดยไม่ล้นถัง"),
    "Case 3: High Grit Vel (รางทรายไหลเร็ว)": (320.0, 250.0, 230.0, 20, 1, 300.0, True, 220, "🔴 **โจทย์ Case 3:** เปิดรางทรายแค่ 1 ราง เม็ดทรายปลิวหลุด! **ภารกิจ:** ปรับความเร็วในรางให้อยู่ในช่วง 0.25–0.35 m/s"),
    "Case 4: Low Flow & Odor (น้ำน้อย/มีกลิ่น)": (80.0, 240.0, 210.0, 15, 3, 180.0, False, 220, "🔴 **โจทย์ Case 4:** น้ำเข้า 80 m³/hr รางทรายช้า ถัง EQ จะแห้งและเหม็น **ภารกิจ:** ปรับรางทราย เปิดกวน EQ คุมระดับ 20–85%"),
    "Case 5: Clarifier Washout (ตะกอนล้น)": (350.0, 280.0, 340.0, 20, 2, 350.0, True, 140, "🔴 **โจทย์ Case 5:** พื้นที่ถังตกตะกอนเล็ก (140 m²) ตะกอนหลุด! **ภารกิจ:** เพิ่มพื้นที่ถังหรือลด Q_out ให้ SOR 25–40 และกำจัด TSS ≥ 55%"),
    "Case 6: Combined Crisis (วิกฤตซ้อน)": (410.0, 450.0, 380.0, 85, 1, 400.0, False, 180, "🚨 **โจทย์ Case 6:** ขยะตัน 85%, รางทราย 1 ราง, กวน EQ ดับ, ถังตกตะกอนล้น **ภารกิจ:** แก้ทุกหน่วยให้ผ่านเกณฑ์พร้อมกัน!")
}

st.sidebar.header("🎯 เลือกโจทย์สถานการณ์")
scenario = st.sidebar.selectbox("Case Study:", list(CASES.keys()), label_visibility="collapsed")
def_qin, def_bod, def_tss, def_debris, def_channels, def_qout, def_mixer, def_area, case_desc = CASES[scenario]

st.sidebar.header("⚙️ ควบคุมระบบ (Controls)")
q_in = st.sidebar.slider("น้ำเข้า Q_in (m³/hr)", 50.0, 500.0, def_qin, step=10.0, key=f"qin_{scenario}")
bod_in = st.sidebar.slider("BOD ขาเข้า (mg/L)", 100.0, 600.0, def_bod, step=10.0, key=f"bod_{scenario}")
tss_in = st.sidebar.slider("TSS ขาเข้า (mg/L)", 100.0, 500.0, def_tss, step=10.0, key=f"tss_{scenario}")
debris_load = st.sidebar.slider("1. ขยะหน้าตะแกรง (%)", 0, 100, def_debris, step=5, key=f"deb_{scenario}")
rake_active = st.sidebar.checkbox("เปิดเครื่องกวาดขยะ (Auto Rake)", value=False, key=f"rake_{scenario}")
if rake_active:
    debris_load = max(8, debris_load - 68)
active_channels = st.sidebar.radio("2. รางดักกรวดทราย (Channels)", [1, 2, 3], index=def_channels - 1, horizontal=True, key=f"ch_{scenario}")
eq_volume = st.sidebar.number_input("3. ปริมาตรถัง EQ (m³)", 200, 2000, 600, step=50, key=f"eqv_{scenario}")
q_out_eq = st.sidebar.slider("สูบออกจาก EQ Q_out (m³/hr)", 50.0, 450.0, def_qout, step=10.0, key=f"qout_{scenario}")
eq_mixer = st.sidebar.checkbox("เปิดกวน/เติมอากาศ EQ (Mixer)", value=def_mixer, key=f"mix_{scenario}")
clarifier_area = st.sidebar.number_input("4. พื้นที่ถังตกตะกอน (m²)", 100, 600, def_area, step=20, key=f"area_{scenario}")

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

st.markdown("### 💧 ห้องปฏิบัติการจำลอง: ระบบบำบัดน้ำเสียทางกายภาพ *(Physical Wastewater Treatment Lab)*")
if scenario == "Normal Operation (สภาวะปกติ)":
    st.info(case_desc)
elif "Case 1" in scenario:
    st.info(case_desc)
    if headloss <= 0.15:
        st.success("🎉 **ผ่านเกณฑ์ Case 1!** ลดค่า Headloss สำเร็จ")
    else:
        st.error(f"❌ **ยังไม่ผ่าน Case 1:** Headloss = {headloss:.2f} m (ต้อง ≤ 0.15 m)")
elif "Case 2" in scenario:
    st.info(case_desc)
    if 25 <= sor <= 40 and eq_level_pct < 95:
        st.success("🎉 **ผ่านเกณฑ์ Case 2!** คุมค่า SOR และ EQ Tank สำเร็จ")
    else:
        st.error(f"❌ **ยังไม่ผ่าน Case 2:** SOR = {sor:.1f}, EQ Level = {eq_level_pct:.0f}% (ต้องคุม SOR 25–40)")
elif "Case 3" in scenario:
    st.info(case_desc)
    if 0.25 <= v_grit <= 0.35:
        st.success("🎉 **ผ่านเกณฑ์ Case 3!** ความเร็วรางทรายเหมาะสม")
    else:
        st.error(f"❌ **ยังไม่ผ่าน Case 3:** Vel = {v_grit:.2f} m/s (ต้อง 0.25–0.35 m/s)")
elif "Case 4" in scenario:
    st.info(case_desc)
    if 0.20 <= v_grit <= 0.35 and eq_mixer and 20 <= eq_level_pct <= 85:
        st.success("🎉 **ผ่านเกณฑ์ Case 4!** แก้ปัญหาน้ำน้อยและกลิ่นสำเร็จ")
    else:
        st.error("❌ **ยังไม่ผ่าน Case 4:** เช็กความเร็วทราย เปิดกวน EQ และคุมระดับ 20–85%")
elif "Case 5" in scenario:
    st.info(case_desc)
    if 25 <= sor <= 40 and tss_removal >= 55.0:
        st.success("🎉 **ผ่านเกณฑ์ Case 5!** แก้ปัญหาตะกอนล้นสำเร็จ")
    else:
        st.error(f"❌ **ยังไม่ผ่าน Case 5:** SOR = {sor:.1f}, TSS -{tss_removal:.0f}% (ต้อง SOR 25–40, TSS ≥ 55%)")
elif "Case 6" in scenario:
    st.info(case_desc)
    ok_all = (headloss <= 0.15) and (0.25 <= v_grit <= 0.35) and eq_mixer and (15 < eq_level_pct < 95) and (25 <= sor <= 40)
    if ok_all:
        st.success("🏆 **ผ่านเกณฑ์ Case 6 ครบทั้ง 4 หน่วยบำบัด!**")
    else:
        st.warning("⚠️ **ยังไม่ผ่าน Case 6:** ยังแก้ไขไม่ครบทั้ง 4 หน่วยบำบัด")

html_code = (
    "<!DOCTYPE html><html><head><style>"
    "body{margin:0;background:#0f172a;font-family:sans-serif;color:#f8fafc;overflow:hidden;}"
    ".box{width:100%;border-radius:10px;border:1px solid #334155;overflow:hidden;}"
    "canvas{display:block;width:100%;height:265px;background:linear-gradient(180deg,#1e293b,#090d16);}"
    ".leg{display:flex;justify-content:center;gap:18px;padding:5px;background:#1e293b;font-size:12px;border-top:1px solid #334155;}"
    ".dot{width:10px;height:10px;border-radius:50%;display:inline-block;margin-right:5px;}"
    "</style></head><body><div class='box'><canvas id='c' width='1200' height='265'></canvas>"
    "<div class='leg'>"
    "<span><i class='dot' style='background:#ef4444'></i>ขยะชิ้นใหญ่ (Debris)</span>"
    "<span><i class='dot' style='background:#facc15'></i>กรวด/ทราย (Grit)</span>"
    "<span><i class='dot' style='background:#92400e'></i>ตะกอนแขวนลอย (TSS)</span>"
    "<span><i class='dot' style='background:#38bdf8'></i>ฟองอากาศ (Aeration)</span>"
    "<span><i class='dot' style='background:#a3e635'></i>ไขมันลอยผิว (Scum)</span>"
    "</div></div><script>"
    "const c=document.getElementById('c'),ctx=c.getContext('2d');"
    f"const P={{qIn:{q_in},hl:{headloss},deb:{debris_load},rake:{'true' if rake_active else 'false'},vg:{v_grit},ch:{active_channels},eqL:{eq_level_pct},mix:{'true' if eq_mixer else 'false'},qOut:{q_out_eq},sor:{sor},tssR:{tss_removal}}};"
    "const debris=Array.from({length:Math.max(4,Math.floor(P.deb/4))},(_,i)=>({x:70+Math.random()*140,y:115+Math.random()*65,s:5+Math.random()*4,col:i%2?'#ef4444':'#f97316'}));"
    "const grits=Array.from({length:35},()=>({x:270+Math.random()*230,y:105+Math.random()*65}));"
    "const bubs=Array.from({length:30},()=>({x:560+Math.random()*210,y:90+Math.random()*140,r:2+Math.random()*2.5,sp:0.8+Math.random()*1.4}));"
    "const flocs=Array.from({length:45},()=>({x:840+Math.random()*260,y:85+Math.random()*140,vy:0.2+Math.random()*0.4}));"
    "let t=0;"
    "function pipe(x1,y1,x2,y2,sp,col){"
    "ctx.strokeStyle='#475569';ctx.lineWidth=14;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke();"
    "ctx.strokeStyle=col;ctx.lineWidth=8;ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke();"
    "ctx.fillStyle='#fff';const L=Math.hypot(x2-x1,y2-y1),off=(t*sp)%28;"
    "for(let d=off;d<L-8;d+=28){const k=d/L;ctx.beginPath();ctx.arc(x1+(x2-x1)*k,y1+(y2-y1)*k,2,0,6.28);ctx.fill();}}"
    "function tank(x,y,w,h,th,en){"
    "ctx.fillStyle='#f8fafc';ctx.font='bold 13px sans-serif';ctx.textAlign='center';ctx.fillText(th,x+w/2,y-20);"
    "ctx.fillStyle='#94a3b8';ctx.font='11px sans-serif';ctx.fillText(en,x+w/2,y-6);"
    "ctx.strokeStyle='#64748b';ctx.lineWidth=4;ctx.strokeRect(x,y,w,h);}"

    "function loop(){t++;ctx.clearRect(0,0,1200,265);const fSp=Math.max(0.4,P.qIn/200);"
    "pipe(10,125,65,125,fSp,'#5c4033');ctx.fillStyle='#cbd5e1';ctx.font='bold 11px sans-serif';ctx.textAlign='left';ctx.fillText('Influent',12,108);ctx.fillText(P.qIn+' m³/h',12,148);"
    "tank(65,70,160,125,'1. ตะแกรงดักขยะ','Bar Screen');"
    "const up=Math.min(45,P.hl*105),wy1=115-up;"
    "ctx.fillStyle='rgba(92,64,51,0.88)';ctx.fillRect(67,wy1,108,193-wy1);ctx.fillStyle='rgba(105,75,58,0.82)';ctx.fillRect(175,115,48,78);"
    "ctx.strokeStyle='#93c5fd';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(67,wy1+Math.sin(t*0.1)*1.5);ctx.lineTo(175,wy1-Math.sin(t*0.1)*1.5);ctx.stroke();"
    "ctx.strokeStyle='#cbd5e1';ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(155,193);ctx.lineTo(185,60);ctx.stroke();"
    "debris.forEach((d,i)=>{let dy=d.y,dx=d.x;if(P.rake){const cy=(t*1.5+i*12)%125;dy=185-cy;dx=155+(cy/125)*30-6;}else{dx=152+((193-d.y)/133)*28-8+Math.sin(t*0.05+i)*2;}ctx.fillStyle=d.col;ctx.fillRect(dx,dy,d.s,d.s*0.7);});"
    "if(P.rake){const rp=((t*1.5)%125)/125,rx=155+rp*30,ry=190-rp*130;ctx.strokeStyle='#38bdf8';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(rx-12,ry);ctx.lineTo(rx+6,ry);ctx.stroke();}"
    "ctx.fillStyle=P.hl>0.3?'#f87171':(P.hl>0.15?'#fbbf24':'#4ade80');ctx.font='bold 11px sans-serif';ctx.textAlign='center';ctx.fillText('ΔH: '+P.hl.toFixed(2)+' m',145,212);"
    "pipe(225,135,265,135,fSp,'#694b3a');"
    "tank(265,85,240,110,'2. รางดักกรวดทราย ('+P.ch+' ราง)','Grit Chamber');"
    "ctx.fillStyle='rgba(115,85,65,0.82)';ctx.fillRect(267,105,236,88);ctx.fillStyle='#ca8a04';ctx.fillRect(267,181,236,12);"
    "grits.forEach(p=>{p.x+=P.vg*6.5;if(p.y<180)p.y+=0.85;if(P.vg>0.35&&p.x>460&&p.y>145)p.y-=0.9;if(p.x>502){p.x=270;p.y=108+Math.random()*25;}ctx.fillStyle='#facc15';ctx.beginPath();ctx.arc(p.x,p.y,2.5,0,6.28);ctx.fill();});"
    "ctx.fillStyle=(P.vg>=0.25&&P.vg<=0.35)?'#4ade80':'#f87171';ctx.fillText('Vel: '+P.vg.toFixed(2)+' m/s',385,212);"
    "pipe(505,135,550,135,fSp,'#735541');"
    "tank(550,60,230,175,'3. ถังปรับเสถียร','Equalization (EQ) Tank');"
    "const eqH=Math.max(15,(P.eqL/100)*165),eqY=233-eqH;"
    "ctx.fillStyle=P.eqL>=95?'rgba(220,38,38,0.68)':'rgba(120,92,72,0.84)';ctx.fillRect(552,eqY,226,eqH);"
    "ctx.strokeStyle='#7dd3fc';ctx.lineWidth=2;ctx.beginPath();for(let wx=552;wx<=778;wx+=10){const wy=eqY+Math.sin(t*0.08+wx*0.05)*2;wx===552?ctx.moveTo(wx,wy):ctx.lineTo(wx,wy);}ctx.stroke();"
    "if(P.mix){ctx.strokeStyle='#94a3b8';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(570,227);ctx.lineTo(760,227);ctx.stroke();"
    "bubs.forEach(b=>{b.y-=b.sp;if(b.y<eqY+4){b.y=225;b.x=565+Math.random()*200;}if(b.y>eqY){ctx.fillStyle='rgba(186,230,253,0.78)';ctx.beginPath();ctx.arc(b.x+Math.sin(t*0.1+b.y)*2,b.y,b.r,0,6.28);ctx.fill();}});}else{ctx.fillStyle='#451a03';ctx.fillRect(552,219,226,14);}"
    "ctx.fillStyle='#f8fafc';ctx.fillText('Level: '+P.eqL.toFixed(0)+'% | Q_out: '+P.qOut+' m³/h',665,252);"
    "const qOutSp=Math.max(0.4,P.qOut/200);pipe(780,210,830,115,qOutSp,'#785c48');"
    "tank(830,65,290,170,'4. ถังตกตะกอนขั้นต้น','Primary Sedimentation Tank');"
    "const al=Math.max(0.28,0.78-(P.tssR/100)*0.55);ctx.fillStyle='rgba(56,130,165,'+al+')';ctx.fillRect(832,82,286,128);"
    "ctx.fillStyle='#451a03';ctx.fillRect(832,210,286,23);ctx.fillStyle='rgba(163,230,53,0.68)';ctx.fillRect(835,82,250,5);ctx.fillStyle='#475569';ctx.fillRect(962,78,26,52);"
    "const sc=Math.sin(t*0.03)*18;ctx.strokeStyle='#cbd5e1';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(975,130);ctx.lineTo(975,208);ctx.moveTo(860+sc,208);ctx.lineTo(1090+sc,208);ctx.stroke();"
    "flocs.forEach(f=>{if(P.sor/35>1.25){f.x+=1.4;f.y-=0.35;}else{f.y+=f.vy;f.x+=(f.x>975?0.25:-0.25);}if(f.y>208||f.x>1112||f.x<835||f.y<84){f.x=975+(Math.random()-0.5)*40;f.y=120+Math.random()*20;}ctx.fillStyle='#92400e';ctx.beginPath();ctx.arc(f.x,f.y,2.8,0,6.28);ctx.fill();});"
    "ctx.fillStyle=(P.sor>=25&&P.sor<=40)?'#4ade80':'#f87171';ctx.fillText('SOR: '+P.sor.toFixed(1)+' m³/m²·d | TSS -'+P.tssR.toFixed(0)+'%',975,252);"
    "pipe(1120,92,1190,92,qOutSp,P.tssR>=52?'#38bdf8':'#7dd3fc');ctx.fillStyle='#38bdf8';ctx.textAlign='right';ctx.fillText('Effluent',1190,78);"
    "pipe(975,233,975,262,0.5,'#451a03');ctx.fillStyle='#d97706';ctx.textAlign='left';ctx.fillText('Sludge',986,258);"
    "requestAnimationFrame(loop);}loop();</script></body></html>"
)
components.html(html_code, height=300)

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("1. Headloss", f"{headloss:.2f} m", f"Clog {debris_load}%", delta_color="inverse")
c2.metric("2. Grit Vel", f"{v_grit:.2f} m/s", f"Rem {grit_eff:.0f}%")
c3.metric("3. EQ Level", f"{eq_level_pct:.0f} %", f"Out {q_out_eq:.0f} m³/h")
c4.metric("4. Clarifier SOR", f"{sor:.1f}", "เกณฑ์ 25–40")
c5.metric("Effluent BOD", f"{bod_eff:.1f} mg/L", f"-{bod_removal:.0f}%")
c6.metric("Effluent TSS", f"{tss_eff:.1f} mg/L", f"-{tss_removal:.0f}%")

tab1, tab2 = st.tabs(["📈 กราฟการหน่วงอัตราการไหลของ EQ Tank (Hydrograph)", "📝 บันทึกผลการทดลอง (Lab Data Sheet)"])
with tab1:
    hrs = np.arange(0, 24)
    pat = 0.7 + 0.4 * np.sin((hrs - 7) * np.pi / 12) + 0.2 * np.cos((hrs - 18) * np.pi / 6)
    st.line_chart(pd.DataFrame({"Hour": hrs, "Influent Q_in": q_in * pat, "EQ Outflow Q_out": np.full(24, q_out_eq)}).set_index("Hour"), height=150)
with tab2:
    b1, b2, b3 = st.columns([1.2, 1.2, 3])
    with b1:
        if st.button("➕ บันทึกค่าการทดลอง", type="primary", use_container_width=True):
            row = (len(st.session_state.lab_records) + 1, scenario.partition(" (")[0], q_in, round(headloss, 2), round(v_grit, 2), q_out_eq, round(eq_level_pct, 1), round(sor, 1), round(tss_eff, 1), round(bod_eff, 1))
            st.session_state.lab_records.append(row)
    with b2:
        if st.button("🗑️ ล้างตาราง", use_container_width=True):
            st.session_state.lab_records = []
            st.rerun()
    if st.session_state.lab_records:
        cols = ["Run", "Scenario", "Q_in", "Headloss(m)", "Vel(m/s)", "Q_out", "EQ(%)", "SOR", "Eff_TSS", "Eff_BOD"]
        df_rec = pd.DataFrame(st.session_state.lab_records, columns=cols)
        with b3:
            st.download_button("📥 ดาวน์โหลดผลแล็บ (CSV)", df_rec.to_csv(index=False).encode("utf-8-sig"), "physical_ww_lab.csv", "text/csv")
        st.dataframe(df_rec, height=120, use_container_width=True)

