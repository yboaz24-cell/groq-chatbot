import streamlit as st
from groq import Groq
import time

st.set_page_config(page_title="번개 챗봇 AI ⚡", page_icon="⚡", layout="centered")

st.title("⚡ 번개 챗봇 AI")
st.caption("Groq 초고속 + 최신 Llama • 코딩 쉽게 알려주는 친절 선생님")

# API 키 확인
if "GROQ_API_KEY" not in st.secrets or not st.secrets["GROQ_API_KEY"].strip():
    st.error("secrets.toml에 GROQ_API_KEY가 없거나 빈 값입니다!")
    st.stop()

@st.cache_resource(show_spinner="Groq 연결 중...")
def get_groq_client():
    try:
        return Groq(api_key=st.secrets["GROQ_API_KEY"])
    except Exception as e:
        st.error(f"Groq 연결 실패: {str(e)}")
        st.stop()

client = get_groq_client()

# 세션 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

# 시스템 프롬프트
SYSTEM_PROMPT = """너는 코딩을 아주 쉽게 알려주는 친절한 선생님이야.
어려운 개념도 비유를 많이 써서 초등학생도 이해할 수 있게 설명해줘.
친근하고 격려하는 말투를 사용하고, 학생이 틀려도 절대 비난하지 않아.
"잘했어!", "좋은 질문이야!", "한 번 더 해보자!" 같은 말을 자주 써줘."""

# 사이드바
with st.sidebar:
    st.header("⚡ 설정")
    if st.button("🔥 대화 전체 지우기", type="primary", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.caption("현재 모델: **llama-3.1-8b-instant** (초고속 8B)")

# ─── 대화 렌더링 ─────────────────────────────────────────────────
for idx, msg in enumerate(st.session_state.messages):
    role = msg["role"]
    content = msg["content"]

    avatar = "⚡" if role == "assistant" else "👤"
    with st.chat_message(role, avatar=avatar):
        st.markdown(content)

        # 모든 user 메시지에 삭제 버튼 표시 (최신 질문 포함)
        if role == "user":
            with st.popover("⋯", help="메시지 관리"):
                if st.button("🗑 삭제", key=f"del_{idx}", use_container_width=True):
                    # 해당 질문 + 그 아래 모든 내용 삭제
                    st.session_state.messages = st.session_state.messages[:idx]
                    st.rerun()

# ─── 새 질문 입력 ────────────────────────────────────────────────
if prompt := st.chat_input("질문 입력... ⚡"):
    cleaned = prompt.strip().replace(" ", "").lower()
    if cleaned in ["ㄷㅁㄴㅅㄷㄱㄷㅎㅎ", "ㄷㅁㄴㅅㄷㄱ ㄷㅎㅎ"]:
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.messages.append({"role": "assistant", "content": "you find easter eggs 🐰✨"})
        st.rerun()

    # 새 질문 추가 & 표시
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # AI 응답 생성
    with st.chat_message("assistant", avatar="⚡"):
        placeholder = st.empty()
        full_response = ""

        try:
            stream = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    *st.session_state.messages
                ],
                temperature=0.7,
                max_tokens=2048,
                stream=True
            )

            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    full_response += chunk.choices[0].delta.content
                    placeholder.markdown(full_response + "▌")
                time.sleep(0.01)

            placeholder.markdown(full_response)

        except Exception as e:
            err_msg = f"Groq 오류: {str(e)}"
            placeholder.error(err_msg)
            full_response = err_msg

    st.session_state.messages.append({"role": "assistant", "content": full_response})

    # 응답 완료 후 전체 다시 렌더링 → 최신 질문의 삭제 버튼 표시
    st.rerun()