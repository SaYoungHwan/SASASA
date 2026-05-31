import streamlit as st
import pandas as pd

# =========================
# 기본 설정
# =========================
st.set_page_config(page_title="FitInsight", layout="wide")

# =========================
# 스타일 적용
# =========================
st.markdown(
    """
    <style>
    .main {
        background-color: #0E1117;
    }

    div[data-testid="stMetric"] {
        background-color: #161B22;
        border: 1px solid #30363D;
        padding: 20px;
        border-radius: 16px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.25);
    }

    div[data-testid="stMetricLabel"] {
        font-size: 15px;
        color: #9CA3AF;
    }

    div[data-testid="stMetricValue"] {
        font-size: 34px;
        font-weight: 700;
        color: #FFFFFF;
    }

    .section-card {
        background-color: #161B22;
        border: 1px solid #30363D;
        padding: 22px;
        border-radius: 16px;
        margin-bottom: 18px;
    }

    .blue-box {
        background-color: #102A43;
        border-left: 5px solid #2388FF;
        padding: 20px;
        border-radius: 14px;
        line-height: 1.8;
    }

    .green-box {
        background-color: #0F3D2E;
        border-left: 5px solid #21C55D;
        padding: 20px;
        border-radius: 14px;
        line-height: 1.8;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# =========================
# 데이터 불러오기
# =========================
df = pd.read_csv("운동효율_건강검진_최종분석용데이터.csv", encoding="utf-8-sig")

# =========================
# 사이드바
# =========================
with st.sidebar:
    st.title("FitInsight")
    st.caption("스마트워치 기반 운동효율 분석")

    st.divider()

    menu = st.radio(
        "메뉴",
        ["대시보드", "개인 분석", "운동 추천", "내일 루틴", "데이터 미리보기"]
    )

    st.divider()

    st.markdown("### 사용자 정보 입력")

    gender = st.selectbox("성별", ["남", "여"])
    age = st.number_input("나이", min_value=10, max_value=90, value=25)
    height = st.number_input("키(cm)", min_value=120.0, max_value=220.0, value=175.0)
    weight = st.number_input("몸무게(kg)", min_value=30.0, max_value=150.0, value=70.0)
    goal = st.selectbox("운동목표", ["체지방감량", "근력증가", "심폐지구력향상", "건강관리"])
    available_time = st.slider("운동 가능 시간(분)", 20, 120, 60, step=10)

    st.divider()

    st.markdown("### 현재 기능")
    st.success("사용자 입력")
    st.success("유사 사용자 분석")
    st.success("운동 추천")
    st.success("내일 루틴 추천")

# =========================
# BMI 계산
# =========================
bmi = weight / ((height / 100) ** 2)

if bmi < 18.5:
    bmi_class = "저체중"
elif bmi < 23:
    bmi_class = "정상"
elif bmi < 25:
    bmi_class = "과체중"
else:
    bmi_class = "비만"

# =========================
# 유사 사용자 기반 추천 분석 계산
# =========================
similar_users = df[
    (df["성별"] == gender) &
    (df["BMI분류"] == bmi_class) &
    (df["운동목표"] == goal)
].copy()

if len(similar_users) == 0:
    similar_users = df[
        (df["성별"] == gender) &
        (df["BMI분류"] == bmi_class)
    ].copy()

if len(similar_users) == 0:
    similar_users = df.copy()

similar_users["유사도거리"] = (
    abs(similar_users["나이"] - age) +
    abs(similar_users["키(cm)"] - height) +
    abs(similar_users["몸무게(kg)"] - weight) +
    abs(similar_users["운동시간(분)"] - available_time)
)

# 유사 사용자가 없을 경우 전체 데이터 사용
if len(similar_users) == 0:
    similar_users = df.copy()

# 가장 유사한 사용자 1명 선택
best_user = similar_users.sort_values("유사도거리").iloc[0]

# CSV 값이 비어 있거나 컬럼이 없을 때를 대비한 안전 함수
def safe_value(row, col, default):
    if col in row.index and pd.notna(row[col]):
        return row[col]
    return default

# CSV에 있는 값을 그대로 사용하되, 오류 방지 기본값 설정
exercise_type = safe_value(best_user, "운동종류", "걷기")
recommended_exercise = safe_value(best_user, "추천운동", exercise_type)
recommended_intensity = safe_value(best_user, "추천강도", "중강도")
injury_warning = safe_value(best_user, "부상주의여부", "안전")
avg_calorie = safe_value(best_user, "칼로리소모량(kcal)", 0)
avg_efficiency = safe_value(best_user, "운동효율점수", 0)
next_time = safe_value(best_user, "다음운동시간추천(분)", 24)

# =========================
# 오늘 운동 기반 내일 운동 추천 계산
# =========================
def muscle_fatigue_analysis(exercise):
    if exercise in ["러닝", "인터벌트레이닝", "사이클"]:
        return {
            "피로부위": "하체 및 심폐",
            "피로도": "높음",
            "내일운동": "상체 웨이트트레이닝 또는 요가",
            "내일강도": "중하",
            "이유": "오늘 하체와 심폐 사용량이 높기 때문에 내일은 하체 부담을 줄이고 상체 중심 운동이나 회복 운동을 추천합니다."
        }
    elif exercise in ["웨이트트레이닝", "러닝+웨이트"]:
        return {
            "피로부위": "전신 근육",
            "피로도": "중상",
            "내일운동": "가벼운 걷기 또는 스트레칭",
            "내일강도": "하",
            "이유": "오늘 근력 운동으로 근육 피로가 누적될 수 있어 내일은 회복 중심 운동을 추천합니다."
        }
    elif exercise in ["수영"]:
        return {
            "피로부위": "상체 및 심폐",
            "피로도": "중",
            "내일운동": "하체 근력운동 또는 가벼운 걷기",
            "내일강도": "중하",
            "이유": "오늘 상체와 심폐 사용이 많았기 때문에 내일은 하체 중심 또는 저강도 운동을 추천합니다."
        }
    elif exercise in ["요가", "걷기"]:
        return {
            "피로부위": "전신 피로 낮음",
            "피로도": "낮음",
            "내일운동": "러닝 또는 웨이트트레이닝",
            "내일강도": "중",
            "이유": "오늘 운동 강도가 낮아 회복 부담이 적기 때문에 내일은 중강도 운동을 진행할 수 있습니다."
        }
    else:
        return {
            "피로부위": "전신",
            "피로도": "보통",
            "내일운동": "가벼운 유산소 운동",
            "내일강도": "중하",
            "이유": "오늘 운동 정보를 바탕으로 과도한 부담을 피하기 위해 회복 중심 운동을 추천합니다."
        }

tomorrow_result = muscle_fatigue_analysis(exercise_type)

# =========================
# 공통 제목
# =========================
st.title("FitInsight")
st.subheader("스마트워치 기반 개인 맞춤 운동효율 분석 및 루틴 추천 시스템")
st.divider()

# =========================
# 페이지 1. 대시보드
# =========================
# =========================
# 페이지 1. 대시보드
# =========================
if menu == "대시보드":
    st.header("대시보드")

    # =========================
    # 핵심 요약 카드
    # =========================
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("전체 데이터 수", f"{len(df):,}명")

    with col2:
        st.metric("평균 운동효율점수", f"{df['운동효율점수'].mean():.1f}점")

    with col3:
        st.metric("평균 칼로리 소모량", f"{df['칼로리소모량(kcal)'].mean():.0f} kcal")

    with col4:
        st.metric("부상주의 비율", f"{(df['부상주의여부'].eq('주의').mean() * 100):.1f}%")

    st.divider()

    # =========================
    # 현재 입력 사용자 요약
    # =========================
    st.subheader("현재 입력 사용자 요약")

    col5, col6, col7, col8 = st.columns(4)

    with col5:
        st.metric("현재 BMI", f"{bmi:.1f}")

    with col6:
        st.metric("BMI 분류", bmi_class)

    with col7:
        st.metric("운동목표", goal)

    with col8:
        st.metric("운동 가능 시간", f"{available_time}분")

    st.divider()

    # =========================
    # 차트 영역
    # =========================
    st.subheader("전체 데이터 분포")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.write("운동효율등급 분포")
        st.bar_chart(df["운동효율등급"].value_counts())

    with chart_col2:
        st.write("운동목표 분포")
        st.bar_chart(df["운동목표"].value_counts())

    chart_col3, chart_col4 = st.columns(2)

    with chart_col3:
        st.write("추천운동 분포")
        st.bar_chart(df["추천운동"].value_counts().head(10))

    with chart_col4:
        st.write("부상주의 여부 분포")
        st.bar_chart(df["부상주의여부"].value_counts())

    st.divider()

    # =========================
    # 유사 사용자 요약
    # =========================
    st.subheader("유사 사용자 그룹 요약")

    col9, col10, col11 = st.columns(3)

    with col9:
        st.metric("유사 사용자 수", f"{len(similar_users):,}명")

    with col10:
        st.metric("유사 사용자 평균 운동효율점수", f"{similar_users['운동효율점수'].mean():.1f}점")

    with col11:
        st.metric("유사 사용자 평균 칼로리", f"{similar_users['칼로리소모량(kcal)'].mean():.0f} kcal")

# =========================
# 페이지 2. 개인 분석
# =========================
# =========================
# 페이지 2. 개인 분석
# =========================
elif menu == "개인 분석":
    st.header("개인 분석")

    st.info("사용자 정보는 왼쪽 사이드바에서 입력할 수 있습니다.")

    st.divider()

    # =========================
    # 입력 정보 요약 카드
    # =========================
    st.subheader("입력 정보 요약")

    col3, col4, col5, col6 = st.columns(4)

    with col3:
        st.metric("BMI", f"{bmi:.1f}")

    with col4:
        st.metric("BMI 분류", bmi_class)

    with col5:
        st.metric("운동목표", goal)

    with col6:
        st.metric("운동 가능 시간", f"{available_time}분")

    st.write("입력한 정보")

    st.dataframe(
        pd.DataFrame({
            "성별": [gender],
            "나이": [age],
            "키(cm)": [height],
            "몸무게(kg)": [weight],
            "BMI": [round(bmi, 1)],
            "BMI분류": [bmi_class],
            "운동목표": [goal],
            "운동가능시간(분)": [available_time]
        }),
        use_container_width=True
    )

    st.divider()

    # =========================
    # BMI 해석
    # =========================
    st.subheader("BMI 해석")

    if bmi_class == "저체중":
        bmi_message = "현재 BMI는 저체중 범위입니다. 근력 증가와 건강관리를 목표로 한 운동이 적합합니다."
    elif bmi_class == "정상":
        bmi_message = "현재 BMI는 정상 범위입니다. 운동목표에 따라 체지방 감량, 근력 증가, 심폐지구력 향상을 선택적으로 진행할 수 있습니다."
    elif bmi_class == "과체중":
        bmi_message = "현재 BMI는 과체중 범위입니다. 체지방 감량과 심폐지구력 향상을 위한 중강도 운동이 적합합니다."
    else:
        bmi_message = "현재 BMI는 비만 범위입니다. 고강도 운동보다는 부상 위험을 고려한 저중강도 운동부터 시작하는 것이 적합합니다."

    st.markdown(
        f"""
        <div class="blue-box">
        <b>BMI 분석 결과</b><br><br>
        입력한 사용자의 BMI는 <b>{bmi:.1f}</b>이며, BMI 분류는 <b>{bmi_class}</b>입니다.<br>
        {bmi_message}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # =========================
    # 유사 사용자 평균 비교
    # =========================
    st.subheader("유사 사용자 평균 비교")

    col7, col8, col9 = st.columns(3)

    with col7:
        st.metric("유사 사용자 수", f"{len(similar_users):,}명")

    with col8:
        st.metric("유사 사용자 평균 BMI", f"{similar_users['BMI'].mean():.1f}")

    with col9:
        st.metric("유사 사용자 평균 운동효율점수", f"{similar_users['운동효율점수'].mean():.1f}점")

    col10, col11, col12 = st.columns(3)

    with col10:
        st.metric("유사 사용자 평균 칼로리", f"{similar_users['칼로리소모량(kcal)'].mean():.0f} kcal")

    with col11:
        st.metric("유사 사용자 평균 운동시간", f"{similar_users['운동시간(분)'].mean():.0f}분")

    with col12:
        st.metric("가장 유사한 사용자 거리", f"{best_user['유사도거리']:.1f}")

# =========================
# 페이지 3. 운동 추천
# =========================
# =========================
# 페이지 3. 운동 추천
# =========================
elif menu == "운동 추천":
    st.header("개인 맞춤 운동 추천")

    # =========================
    # 추천운동 강조 박스
    # =========================
    st.markdown(
    f"""
    <div class="blue-box">
    입력한 사용자는 <b>{gender}성, {age}세</b>이며, 
    키 <b>{height:.1f}cm</b>, 몸무게 <b>{weight:.1f}kg</b>, 
    BMI는 <b>{bmi:.1f}({bmi_class})</b>입니다.<br><br>

    사용자의 운동목표는 <b>{goal}</b>이며, 
    최종 분석용 데이터에서 나이, 키, 몸무게, 운동시간이 가장 비슷한 사용자 1명을 찾았습니다.<br><br>

    선택된 유사 사용자의 운동유형은 <b>{exercise_type}</b>이고, 
    CSV 파일에 기록된 추천운동은 <b>{recommended_exercise}</b>입니다.<br>
    추천강도는 <b>{recommended_intensity}</b>, 
    부상주의 여부는 <b>{injury_warning}</b>로 나타났습니다.<br><br>
    </div>
    """,
    unsafe_allow_html=True
)

    st.divider()

    # =========================
    # 추천 결과 카드
    # =========================
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("운동유형", exercise_type)

    with col2:
        st.metric("추천강도", recommended_intensity)

    with col3:
        st.metric("부상주의 여부", injury_warning)

    col4, col5, col6 = st.columns(3)

    with col4:
       st.metric("칼로리 소모량", f"{avg_calorie:.0f} kcal")
       st.metric("운동효율점수", f"{avg_efficiency:.0f}점")
       st.metric("다음 운동 권장 시점", f"{next_time}시간 후")

    st.divider()

    # =========================
    # 추천 이유
    # =========================
    st.subheader("추천 이유")

    st.markdown(
        f"""
        <div class="blue-box">
        입력한 사용자는 <b>{gender}성, {age}세, BMI {bmi:.1f}({bmi_class})</b>이며, 
        운동목표는 <b>{goal}</b>입니다.<br><br>

        최종 분석용 데이터에서 입력값과 가장 유사한 사용자 1명을 찾았고,
        해당 사용자의 CSV 데이터에 기록된 값을 그대로 가져왔습니다.<br><br>

        선택된 유사 사용자의 운동유형은 <b>{exercise_type}</b>이고,
        추천운동은 <b>{recommended_exercise}</b>입니다.<br>
        추천강도는 <b>{recommended_intensity}</b>, 
        부상주의 여부는 <b>{injury_warning}</b>입니다.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # =========================
    # 가장 유사한 사용자 데이터
    # =========================
    st.subheader("가장 유사한 사용자 데이터")

    view_cols = [
        "성별", "나이", "키(cm)", "몸무게(kg)", "BMI", "BMI분류",
        "운동목표", "운동종류", "운동시간(분)",
        "추천운동", "추천강도", "부상주의여부",
        "칼로리소모량(kcal)", "운동효율점수",
        "다음운동시간추천(분)", "주간권장충족여부"
    ]

    existing_cols = [col for col in view_cols if col in best_user.index]

    st.dataframe(
        pd.DataFrame([best_user[existing_cols]]),
        use_container_width=True
    )

# =========================
# 페이지 4. 내일 루틴
# =========================
# =========================
# 페이지 4. 내일 루틴
# =========================
elif menu == "내일 루틴":
    st.header("오늘 운동 효과 및 내일 운동 추천")

    # =========================
    # 오늘 운동 요약
    # =========================
    st.subheader("오늘 운동 요약")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("오늘 수행 운동", exercise_type)

    with col2:
        st.metric("오늘 운동효율점수", f"{avg_efficiency:.0f}점")

    with col3:
        st.metric("칼로리 소모량", f"{avg_calorie:.0f} kcal")

    st.divider()

    # =========================
    # 피로도 분석
    # =========================
    st.subheader("근육 피로도 분석")

    col4, col5, col6 = st.columns(3)

    with col4:
        st.metric("피로 예상 부위", tomorrow_result["피로부위"])

    with col5:
        st.metric("근육 피로도", tomorrow_result["피로도"])

    with col6:
        st.metric("부상주의 여부", injury_warning)

    st.markdown(
        f"""
        <div class="blue-box">
        오늘 <b>{exercise_type}</b> 운동을 수행한 것으로 가정하면, 
        <b>{tomorrow_result["피로부위"]}</b> 부위의 피로도가 
        <b>{tomorrow_result["피로도"]}</b> 수준으로 예상됩니다.<br><br>

        따라서 다음 운동은 같은 부위에 부담이 반복되지 않도록 조정하는 것이 필요합니다.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # =========================
    # 내일 추천 루틴
    # =========================
    st.subheader("내일 추천 루틴")

    st.markdown(
        f"""
        <div class="green-box">
        <h3>내일 추천운동</h3>
        <h1>{tomorrow_result["내일운동"]}</h1>
        <p>추천강도: <b>{tomorrow_result["내일강도"]}</b></p>
        <p>예상 효과: <b>회복 및 운동 지속성 향상</b></p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # =========================
    # 추천 이유
    # =========================
    st.subheader("내일 루틴 추천 이유")

    st.success(
        f"""
        오늘 운동: {exercise_type}

        피로 예상 부위: {tomorrow_result["피로부위"]}

        근육 피로도: {tomorrow_result["피로도"]}

        내일 추천운동: {tomorrow_result["내일운동"]}

        내일 추천강도: {tomorrow_result["내일강도"]}

        추천 이유: {tomorrow_result["이유"]}
        """
    )

# =========================
# 페이지 5. 데이터 미리보기
# =========================
elif menu == "데이터 미리보기":
    st.header("데이터 미리보기")

    st.write("데이터 크기:", df.shape)

    st.subheader("전체 데이터 상위 100개")
    st.dataframe(df.head(100), use_container_width=True)

    st.subheader("가장 유사한 사용자 데이터")
    view_cols = [
        "성별", "나이", "키(cm)", "몸무게(kg)", "BMI", "BMI분류",
        "운동목표", "운동종류", "운동시간(분)",
        "추천운동", "추천강도", "부상주의여부",
        "칼로리소모량(kcal)", "운동효율점수",
        "다음운동시간추천(분)", "주간권장충족여부"
    ]

    existing_cols = [col for col in view_cols if col in best_user.index]

    st.dataframe(
        pd.DataFrame([best_user[existing_cols]]),
        use_container_width=True
    )