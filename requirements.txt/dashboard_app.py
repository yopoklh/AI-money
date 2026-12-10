import streamlit as st
import pandas as pd
import numpy as np
import datetime

# 우리가 만든 부품들을 불러옵니다 (Import)
from safety_engine_v4 import AdvancedSafetyEngineV4
from data_fetcher import RealDataFetcher
from personal_manager import PersonalInvestmentManager

# 1. 앱 제목과 설정
st.set_page_config(page_title="My Alpha Guard", layout="wide")
st.title("🛡️ My Alpha Guard: 나를 위한 안정성 주식 도구")
st.markdown("---")

# 2. 부품들 초기화 (한 번만 실행되도록 설정)
@st.cache_resource
def init_components():
    # 한국 종목을 영어 티커로 바꿔주는 지도 (삼성전자, SK하이닉스 등)
    ticker_map = {
        "삼성전자": "005930.KS",
        "SK하이닉스": "000660.KS",
        "LG에너지솔루션": "373220.KS",
        "NAVER": "035420.KS",
        "카카오": "035720.KS",
        "Tesla": "TSLA",
        "Apple": "AAPL",
        "Nvidia": "NVDA"
    }
    return (
        AdvancedSafetyEngineV4(),
        RealDataFetcher(ticker_map=ticker_map),
        PersonalInvestmentManager(ticker_map=ticker_map)
    )

engine, fetcher, manager = init_components()

# 3. 사이드바: 관심 종목 관리
st.sidebar.header("📋 관심 종목 관리")
new_stock = st.sidebar.text_input("종목 이름 입력 (예: 삼성전자, Tesla)")

if st.sidebar.button("관심 종목 추가"):
    if new_stock:
        if manager.add_to_watchlist(new_stock):
            st.sidebar.success(f"'{new_stock}' 추가 완료!")
        else:
            st.sidebar.warning("이미 등록된 종목입니다.")
    else:
        st.sidebar.error("종목 이름을 입력해 주세요.")

if st.sidebar.button("목록 초기화"):
    manager.watchlist = []
    st.sidebar.success("목록이 비워졌습니다.")

st.sidebar.markdown("---")
st.sidebar.subheader("내 관심 목록")
watchlist = manager.get_watchlist()
if watchlist:
    for stock in watchlist:
        st.sidebar.write(f"• {stock}")
else:
    st.sidebar.write("등록된 종목이 없습니다.")

# 4. 메인 화면: 주식 분석
st.subheader("🔍 실시간 종목 분석")

selected_stock = st.selectbox("분석할 종목을 선택하세요", ["직접 입력"] + watchlist)

if selected_stock == "직접 입력":
    input_stock = st.text_input("분석할 종목 이름을 정확히 입력하세요 (예: 삼성전자)")
else:
    input_stock = selected_stock

if input_stock:
    with st.spinner(f"'{input_stock}' 데이터를 가져와 분석 중입니다..."):
        # 데이터 가져오기
        data = fetcher.fetch_all(input_stock)
        
        if data is not None:
            # 화면 구성: 상단 정보
            col1, col2, col3 = st.columns(3)
            current_price = data['prices'][-1]
            price_change = current_price - data['prices'][-2] if len(data['prices']) > 1 else 0
            
            col1.metric("현재 가격", f"{current_price:,.0f}")
            col2.metric("전일 대비", f"{price_change:,.0f}", delta=f"{price_change:,.0f}")
            
            # AI 엔진 분석
            analysis = engine.analyze_stock(data)
            
            # 분석 결과 표시
            st.markdown("---")
            st.subheader("🤖 AI 안전 엔진 분석 결과")
            
            res_col1, res_col2 = st.columns([1, 2])
            
            with res_col1:
                # 상태에 따른 색상 지정
                status = analysis['status']
                if status == "SAFE":
                    st.success(f"상태: {status}")
                elif status == "WATCH":
                    st.warning(f"상태: {status}")
                else:
                    st.error(f"상태: {status}")
                
                st.metric("안전 점수", f"{analysis['score']} / 100")

            with res_col2:
                st.write("**⚠️ 주의/판단 근거:**")
                if analysis['reasons']:
                    for reason in analysis['reasons']:
                        st.write(f"- {reason}")
                else:
                    st.write("특별한 위험 요소가 발견되지 않았습니다.")

            # 차트 그리기
            st.markdown("---")
            st.subheader("📈 가격 변동 차트")
            chart_data = pd.DataFrame({
                'Date': pd.to_datetime(data['price_timestamps'], unit='s'),
                'Price': data['prices']
            }).set_index('Date')
            st.line_chart(chart_data['Price'])
            
        else:
            st.error("데이터를 불러오지 못했습니다. 종목 이름을 다시 확인해 주세요.")

st.markdown("---")
st.caption("💡 이 도구는 참고용이며, 모든 투자의 책임은 본인에게 있습니다. 데이터는 yfinance를 기반으로 합니다.")
