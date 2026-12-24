import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Cost of Living & Inflation in Thailand",
    page_icon="📊",
    layout="wide"
)

NAVY, BLUE, TEAL, ORANGE, RED = "#24476B", "#3978B5", "#259B91", "#E59A49", "#D96B6B"
CPI_COL = "รวมทุกรายการ"
INFLATION_COL = "อัตราเงินเฟ้อ (%YoY)"
MOM_COL = "การเปลี่ยนแปลง CPI (%MoM)"

CATEGORY_COLS = [
    "หมวดอาหารและเครื่องดื่มไม่มีแอลกอฮอล์",
    "หมวดเครื่องนุ่งห่มและรองเท้า",
    "หมวดเคหสถาน",
    "หมวดการตรวจรักษาและบริการส่วนบุคคล",
    "หมวดพาหนะ การขนส่ง และการสื่อสาร",
    "กลุ่มอาหารสดและพลังงาน",
]
YOY_COLS = [f"{c} (%YoY)" for c in CATEGORY_COLS]

SHORT_EN = {
    CPI_COL: "Headline CPI",
    INFLATION_COL: "Headline YoY (%)",
    MOM_COL: "Headline MoM (%)",
    "หมวดอาหารและเครื่องดื่มไม่มีแอลกอฮอล์": "Food & Drinks",
    "หมวดเครื่องนุ่งห่มและรองเท้า": "Clothing & Footwear",
    "หมวดเคหสถาน": "Housing",
    "หมวดการตรวจรักษาและบริการส่วนบุคคล": "Health & Personal Care",
    "หมวดพาหนะ การขนส่ง และการสื่อสาร": "Transport",
    "กลุ่มอาหารสดและพลังงาน": "Fresh Food & Energy",
    "หมวดอาหารและเครื่องดื่มไม่มีแอลกอฮอล์ (%YoY)": "Food & Drinks YoY",
    "หมวดเครื่องนุ่งห่มและรองเท้า (%YoY)": "Clothing & Footwear YoY",
    "หมวดเคหสถาน (%YoY)": "Housing YoY",
    "หมวดการตรวจรักษาและบริการส่วนบุคคล (%YoY)": "Health & Personal Care YoY",
    "หมวดพาหนะ การขนส่ง และการสื่อสาร (%YoY)": "Transport YoY",
    "กลุ่มอาหารสดและพลังงาน (%YoY)": "Fresh Food & Energy YoY",
}

@st.cache_data
def load_data():
    df = pd.read_csv("data/prepared_cpi_thailand.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date").reset_index(drop=True)
    metrics = pd.read_csv("data/model_metrics.csv")
    return df, metrics

@st.cache_resource
def load_model():
    return joblib.load("models/best_cpi_model.joblib")

df, metrics_df = load_data()
best_model = load_model()

# Sidebar
st.sidebar.title("📊 Thailand CPI Dashboard")
st.sidebar.caption("ค่าครองชีพและเงินเฟ้อในประเทศไทย (2017–2026)")

page = st.sidebar.radio(
    "เลือกหน้าแสดงผล",
    ["Overview", "Data Visualization", "Data Storytelling", "Data Forecasting", "Dataset"]
)

st.sidebar.divider()
min_year, max_year = int(df["Year"].min()), int(df["Year"].max())
year_range = st.sidebar.select_slider(
    "เลือกช่วงปีที่ต้องการศึกษา",
    options=list(range(min_year, max_year + 1)),
    value=(min_year, max_year)
)
df_filtered = df[df["Year"].between(year_range[0], year_range[1])].copy()

st.sidebar.info(
    "**แหล่งข้อมูล:** สำนักงานนโยบายและยุทธศาสตร์การค้า (สนค.) กระทรวงพาณิชย์\n\n"
    "**ปีฐาน:** พ.ศ. 2566 = 100"
)

# Header
st.title("Cost of Living and Inflation in Thailand")
st.markdown("แดชบอร์ดวิเคราะห์แนวโน้มดัชนีราคาผู้บริโภค (CPI) และอัตราเงินเฟ้อของประเทศไทย (ม.ค. 2017 – พ.ย. 2026)")
st.divider()

if page == "Overview":
    st.subheader(f"ภาพรวมค่าครองชีพและอัตราเงินเฟ้อ ({year_range[0]} – {year_range[1]})")
    first_cpi, last_cpi = df_filtered[CPI_COL].iloc[0], df_filtered[CPI_COL].iloc[-1]
    cpi_change = ((last_cpi / first_cpi) - 1) * 100
    latest_inf = df_filtered[INFLATION_COL].iloc[-1]
    max_inf_row = df_filtered.loc[df_filtered[INFLATION_COL].idxmax()]
    min_inf_row = df_filtered.loc[df_filtered[INFLATION_COL].idxmin()]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("CPI ล่าสุดในช่วงที่เลือก", f"{last_cpi:.2f} จุด", f"{cpi_change:+.2f}% จากต้นช่วง")
    c2.metric("อัตราเงินเฟ้อล่าสุด (%YoY)", f"{latest_inf:.2f}%", f"เดือน {df_filtered['Date'].iloc[-1]:%Y-%m}")
    c3.metric("เงินเฟ้อสูงสุด (%YoY)", f"{max_inf_row[INFLATION_COL]:.2f}%", f"เดือน {max_inf_row['Date']:%b %Y}")
    c4.metric("เงินเฟ้อต่ำสุด (%YoY)", f"{min_inf_row[INFLATION_COL]:.2f}%", f"เดือน {min_inf_row['Date']:%b %Y}")

    col_left, col_right = st.columns(2)
    with col_left:
        fig_cpi = px.area(df_filtered, x="Date", y=CPI_COL, title="แนวโน้มดัชนีราคาผู้บริโภค (CPI)", color_discrete_sequence=[BLUE])
        fig_cpi.update_layout(hovermode="x unified", height=380)
        st.plotly_chart(fig_cpi, use_container_width=True)

    with col_right:
        fig_inf = px.line(df_filtered, x="Date", y=INFLATION_COL, title="แนวโน้มอัตราเงินเฟ้อรายเดือน (%YoY)", color_discrete_sequence=[TEAL])
        fig_inf.add_hline(y=0, line_dash="dash", line_color="#64748B")
        fig_inf.update_layout(hovermode="x unified", height=380)
        st.plotly_chart(fig_inf, use_container_width=True)

    u1, u2 = st.columns(2)
    u1.success("**ประชาชนทั่วไปและครัวเรือน:** ติดตามแนวโน้มระดับราคาสินค้าและบริการ เพื่อวางแผนรายจ่ายและการออม")
    u2.info("**ผู้ประกอบการรายย่อย:** ติดตามแนวโน้มราคาสินค้าและผลพยากรณ์ CPI เพื่อประกอบการวางแผนต้นทุน")

elif page == "Data Visualization":
    st.subheader(f"การนำเสนอข้อมูลด้วยภาพ ({year_range[0]} – {year_range[1]})")
    tab1, tab2, tab3, tab4 = st.tabs(["1. Line Chart", "2. Bar Chart (รายปี)", "3. Scatter Matrix", "4. Correlation Heatmap"])

    with tab1:
        mode = st.radio("เลือกประเภทตัวชี้วัด", ["ระดับดัชนี CPI (จุด)", "อัตราการเปลี่ยนแปลง (%YoY)"], horizontal=True)
        options = [CPI_COL] + CATEGORY_COLS if mode == "ระดับดัชนี CPI (จุด)" else [INFLATION_COL] + YOY_COLS
        selected_cols = st.multiselect("เลือกหมวดสินค้าที่ต้องการเปรียบเทียบ", options, default=options[:3])
        if selected_cols:
            fig_line = px.line(df_filtered, x="Date", y=selected_cols, title=f"เปรียบเทียบแนวโน้มรายเดือน ({mode})")
            fig_line.update_layout(hovermode="x unified", height=450)
            st.plotly_chart(fig_line, use_container_width=True)

    with tab2:
        annual_df = df_filtered.groupby("Year")[[CPI_COL, INFLATION_COL]].mean().reset_index()
        annual_df["Year_str"] = annual_df["Year"].astype(str)
        b1, b2 = st.columns(2)
        with b1:
            fig_b1 = px.bar(annual_df, x="Year_str", y=CPI_COL, text_auto=".2f", title="ค่าเฉลี่ย CPI รายปี (จุด)", color_discrete_sequence=[BLUE])
            st.plotly_chart(fig_b1, use_container_width=True)
        with b2:
            fig_b2 = px.bar(annual_df, x="Year_str", y=INFLATION_COL, text_auto=".2f", title="ค่าเฉลี่ยอัตราเงินเฟ้อรายปี (%YoY)", color=INFLATION_COL, color_continuous_scale=[RED, "#CBD5E1", ORANGE])
            fig_b2.add_hline(y=0, line_color="#64748B")
            st.plotly_chart(fig_b2, use_container_width=True)

    with tab3:
        pair_cols = [INFLATION_COL] + [YOY_COLS[i] for i in [0, 2, 4, 5]]
        pair_df = df_filtered[pair_cols].rename(columns=SHORT_EN)
        fig_matrix = px.scatter_matrix(pair_df, dimensions=list(pair_df.columns), title="Scatter Matrix (%YoY)", color_discrete_sequence=[TEAL])
        fig_matrix.update_traces(marker=dict(size=5, opacity=0.65))
        fig_matrix.update_layout(height=650)
        st.plotly_chart(fig_matrix, use_container_width=True)

    with tab4:
        corr_cols = [INFLATION_COL] + YOY_COLS
        corr_df = df_filtered[corr_cols].rename(columns=SHORT_EN).corr().round(2)
        fig_heat = px.imshow(corr_df, text_auto=True, zmin=-1, zmax=1, color_continuous_scale="RdBu_r", title="Correlation Heatmap (Pearson r)")
        fig_heat.update_layout(height=550)
        st.plotly_chart(fig_heat, use_container_width=True)

elif page == "Data Storytelling":
    st.subheader("Data Storytelling: 5 ประเด็นสำคัญค่าครองชีพและเงินเฟ้อไทย (2017–2026)")
    st.image("assets/storytelling_summary_6panels.png", use_container_width=True)
    with open("assets/storytelling_summary_6panels.png", "rb") as img_file:
        st.download_button("📥 ดาวน์โหลดภาพสรุป Data Storytelling (PNG)", data=img_file, file_name="storytelling_summary_6panels.png", mime="image/png")

    st.divider()
    s1, s2 = st.columns(2)
    with s1:
        st.markdown("#### Story 1: แนวโน้ม CPI และอัตราเงินเฟ้อ")
        st.write("- ดัชนี CPI เพิ่มขึ้นจาก **91.07 จุด** เป็น **103.28 จุด** (**+13.41%**)\n- เงินเฟ้อต่ำสุด **-3.44%** (พ.ค. 2020) และสูงสุด **7.86%** (ส.ค. 2022)")
        st.markdown("#### Story 3: หมวดสินค้าที่สัมพันธ์กับเงินเฟ้อ")
        st.write("- **กลุ่มอาหารสดและพลังงาน** สัมพันธ์กับเงินเฟ้อรวมสูงสุด (**r = 0.98**)\n- รองลงมาคือ หมวดอาหารฯ (**r = 0.79**) และหมวดพาหนะฯ (**r = 0.77**)")
    with s2:
        st.markdown("#### Story 2: การเปรียบเทียบค่าเฉลี่ยรายปี")
        st.write("- ปี **2022** มีเงินเฟ้อเฉลี่ยสูงสุด (**6.08%**) ส่วนปี **2020** ต่ำสุด (**-0.84%**)\n- ตั้งแต่ปี 2023 ระดับ CPI เฉลี่ยยืนเหนือ **100 จุด** ต่อเนื่อง")
        st.markdown("#### Story 4: รูปแบบการเปลี่ยนแปลงรายเดือน (%MoM)")
        st.write("- **เดือนเมษายน** มีค่าเฉลี่ย MoM สูงสุด (**+0.43%**) และ **เดือนธันวาคม** ต่ำสุด (**-0.18%**)")

elif page == "Data Forecasting":
    st.subheader("Data Forecasting: การพยากรณ์ดัชนีราคาผู้บริโภค (CPI) เดือนถัดไป")
    last3 = df[CPI_COL].tail(3).to_numpy()
    latest_date, latest_cpi = df["Date"].iloc[-1], df[CPI_COL].iloc[-1]
    next_date = latest_date + pd.offsets.MonthBegin(1)

    X_next = pd.DataFrame([[next_date.month, last3[-1], last3[-2], last3[-3], last3.mean()]], columns=["Month", "Lag_1", "Lag_2", "Lag_3", "Rolling_Mean_3"])
    next_pred = float(best_model.predict(X_next)[0])
    best_row = metrics_df[metrics_df["Model"] != "Naive Baseline"].iloc[0]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("โมเดลที่ได้รับเลือก", best_row["Model"])
    m2.metric(f"CPI ล่าสุด ({latest_date:%Y-%m})", f"{latest_cpi:.2f} จุด")
    m3.metric(f"ค่าพยากรณ์ ({next_date:%Y-%m})", f"{next_pred:.2f} จุด", f"{next_pred - latest_cpi:+.2f} จุด")
    m4.metric("RMSE (ชุดทดสอบ 24 เดือน)", f"{best_row['RMSE']:.4f}")

    st.image("assets/cpi_forecasting_result.png", use_container_width=True)
    st.markdown("### ตารางเปรียบเทียบประสิทธิภาพแบบจำลอง")
    st.dataframe(metrics_df.style.format({"MAE": "{:.4f}", "RMSE": "{:.4f}", "MAPE (%)": "{:.2f}%", "R²": "{:.4f}"}), use_container_width=True, hide_index=True)

elif page == "Dataset":
    st.subheader("ชุดข้อมูลหลังการเตรียมข้อมูล (Prepared Dataset)")
    display_df = df_filtered.copy()
    display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    csv_bytes = display_df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button("📥 ดาวน์โหลดชุดข้อมูล (prepared_cpi_thailand.csv)", data=csv_bytes, file_name="prepared_cpi_thailand.csv", mime="text/csv")