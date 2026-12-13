# pip install streamlit
# pip install matplotlib

import streamlit as st
import matplotlib.pyplot as plt

# 페이지 설정: 브라우저 화면을 넓게 사용하고 사이드바를 펼쳐 놓기
st.set_page_config(page_title="그래프 생성 프로그램", layout="wide", initial_sidebar_state="expanded")

# 한글 글꼴과 음수 기호 설정
# Windows에서는 맑은 고딕, Linux 배포 서버에서는 나눔고딕을 사용
from pathlib import Path
from matplotlib import font_manager

font_path = Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf")
if font_path.is_file():
    font_manager.fontManager.addfont(str(font_path))
    plt.rcParams['font.family'] = font_manager.FontProperties(fname=str(font_path)).get_name()
else:
    plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

st.title("📊 그래프 생성 프로그램")
st.caption("여러 데이터 세트를 입력하고 원하는 그래프로 시각화해 보세요.")

# 크기와 색상 선택값을 Matplotlib에서 사용할 값으로 연결하는 딕셔너리
size_data = {
    "작게": (5, 3),
    "보통": (8, 5),
    "크게": (12, 7)
}
color_data = {
    "빨강": "r",
    "파랑": "b",
    "초록": "g",
    "노랑": "y"
}

# 1. 사이드바: 그래프의 종류와 공통 설정을 입력받는 부분
# with st.sidebar 내부의 위젯은 왼쪽 사이드바에 표시됨
with st.sidebar:
    st.header("그래프 설정")
    graph_type = st.selectbox("그래프 종류를 선택해 주세요", ["막대그래프", "꺾은선그래프", "산점도"])
    graph_size = st.selectbox("그래프 크기를 선택해 주세요", ["작게", "보통", "크게"])
    size = size_data[graph_size]
    graph_title = st.text_input("그래프 제목을 입력해 주세요")

    # 자주 사용하지 않는 설정은 접어 두어 화면을 정리함
    with st.expander("세부 설정"):
        grid = st.checkbox("격자선 표시")
        title_width = st.slider("제목 글자 크기", 10, 30, 16, 1)
        label_width = st.slider("레이블 글자 크기", 8, 20, 12, 1)

        # 선택한 그래프 종류에 필요한 설정창만 표시함
        if graph_type == "막대그래프":
            bar_width = st.slider("막대 묶음 너비", 0.1, 1.0, 0.5, 0.1)

        elif graph_type == "꺾은선그래프":
            line_width = st.slider("선 두께", 1, 5, 1, 1)
            linestyle = st.selectbox("선 종류", ["실선", "파선", "점선", "일점쇄선"])
            linestyle_data = {
                "실선": "-",
                "파선": "--",
                "점선": ":",
                "일점쇄선": "-."
            }
            line = linestyle_data[linestyle]

        elif graph_type == "산점도":
            point_size = st.slider("점 크기", 10, 200, 50, 10)
            marker = st.selectbox("점 모양", ["원형", "사각형", "삼각형", "별", "다이아몬드", "X자"])
            marker_data = {
                "원형": "o",
                "사각형": "s",
                "삼각형": "^",
                "별": "*",
                "다이아몬드": "D",
                "X자": "x"
            }
            mark = marker_data[marker]

# 2. 메인 화면: 사용자 정보와 데이터 입력
st.header("1. 데이터 입력")

# columns를 사용하여 입력창을 가로로 배치함
col1, col2 = st.columns(2)
with col1:
    name = st.text_input("이름을 입력해 주세요")
with col2:
    count = st.slider("데이터 세트 개수", 1, 5, 1, 1)

dataX = st.text_input("공통 X축 데이터를 입력해 주세요", placeholder="예: 1, 2, 3, 4, 5")

# 모든 데이터 세트를 저장할 리스트 (반복문 밖에서 한 번만 초기화)
datasets = []

# 사용자가 선택한 개수만큼 입력창을 만들고 각 정보를 딕셔너리로 저장함
for i in range(count):
    st.markdown(f"**데이터 세트 {i+1}**")
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        dataY = st.text_input(f"{i+1}번 Y축 데이터를 입력해 주세요", placeholder="예: 10, 20, 30, 40, 50")
    with col2:
        y_label = st.text_input(f"{i+1}번 범례 이름을 입력해 주세요")
    with col3:
        graph_color = st.selectbox(f"{i+1}번 색깔을 선택해 주세요", ["빨강", "파랑", "초록", "노랑"])

    # 하나의 데이터 세트에 해당하는 이름, Y축 데이터, 색상을 한 묶음으로 저장
    datasets.append({
        "name": y_label,
        "y": dataY,
        "color": graph_color
    })

# X축과 Y축의 공통 이름을 가로로 배치함
col1, col2 = st.columns(2)
with col1:
    x_name = st.text_input("X축 이름을 입력해 주세요")
with col2:
    y_name = st.text_input("Y축 이름을 입력해 주세요")

# data는 datasets 내부의 딕셔너리를 직접 참조하므로 원본 값도 함께 변경됨
for data in datasets:
    data["color"] = color_data[data["color"]]

# 3. 확인 버튼을 눌렀을 때만 데이터 처리 및 그래프 생성
if st.button("그래프 생성"):

    # 쉼표를 공백으로 변경하고, split으로 나눈 뒤 각 원소를 실수로 변환함
    try:
        dataX = dataX.replace(",", " ")
        dataX = dataX.split()
        dataX = list(map(float, dataX))

        # X축은 공통 데이터이므로 한 번만, Y축은 데이터 세트마다 변환함
        for data in datasets:
            data["y"] = data["y"].replace(",", " ")
            data["y"] = data["y"].split()
            data["y"] = list(map(float, data["y"]))

    # 숫자로 변환할 수 없는 입력이 있으면 오류를 표시하고 현재 실행을 중단함
    except ValueError:
        st.error("숫자만 입력해 주세요.")
        st.stop()

    # 각각의 데이터 세트가 비어 있거나 X축과 원소 개수가 다른지 검사함
    for data in datasets:
        if len(dataX) == 0 or len(data["y"]) == 0:
            st.error("데이터를 입력해 주세요.")
            st.stop()

        if len(dataX) != len(data["y"]):
            st.error(f"{data['name']}의 데이터 개수가 X축과 다릅니다.")
            st.stop()

    st.header("2. 그래프 결과")
    st.write(name, "님 환영합니다")
    st.write(graph_type, "를 선택하셨습니다")

    # 입력 데이터 확인 영역은 접어 두고 필요한 경우에만 확인함
    with st.expander("입력한 데이터 확인"):
        st.write("X축 데이터:", dataX)
        st.write("Y축 데이터:")
        for data in datasets:
            st.write(data["name"], data["y"])

    # Figure를 한 번만 생성하여 모든 데이터 세트를 같은 그래프에 표시함
    plt.figure(figsize=size)

    # enumerate로 데이터 세트의 인덱스(i)와 딕셔너리(data)를 함께 가져옴
    for i, data in enumerate(datasets):

        if graph_type == "막대그래프":
            # 여러 막대를 한 묶음으로 표시하기 위해 전체 너비를 개수만큼 나눔
            width = bar_width / count
            center = (count - 1) / 2  # 인덱스의 정중앙
            position = i - center    # 가운데를 기준으로 이동할 칸 수
            offset = position * width  # 실제 X좌표 이동 거리

            # 원본 X축은 유지하고, 막대의 중심 좌표만 좌우로 이동함
            newX = [x + offset for x in dataX]
            plt.bar(newX, data["y"], color=data["color"], width=width, label=data["name"])

        elif graph_type == "꺾은선그래프":
            plt.plot(dataX, data["y"], color=data["color"], linewidth=line_width, linestyle=line, label=data["name"])

        elif graph_type == "산점도":
            plt.scatter(dataX, data["y"], color=data["color"], s=point_size, marker=mark, label=data["name"])

    # 4. 모든 데이터 세트에 적용되는 공통 그래프 설정
    # 반복문 밖에서 한 번만 적용하고 눈금은 원본 X좌표에 표시함
    plt.grid(grid)
    plt.title(graph_title, fontsize=title_width)
    plt.xticks(dataX)
    plt.xlabel(x_name, fontsize=label_width)
    plt.ylabel(y_name, fontsize=label_width, rotation=0, labelpad=20)
    plt.legend()  # 각 그래프에 전달한 label을 이용해 범례 표시
    plt.tight_layout()  # 제목과 축 이름이 잘리지 않도록 여백 자동 조정

    # 현재 Figure를 가져와 웹 화면에 출력하고 사용이 끝난 Figure를 닫음
    fig = plt.gcf()
    st.pyplot(fig)
    plt.close(fig)
