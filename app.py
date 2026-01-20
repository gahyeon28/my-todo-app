import streamlit as st
from datetime import datetime
import json
import os

# 1. 페이지 설정 및 디자인
st.set_page_config(page_title="Pro Todo Planner", layout="centered")

st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .task-card {
        background-color: #ffffff;
        padding: 18px;
        border-radius: 14px;
        margin-bottom: 12px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.03);
        border: 1px solid #f0f0f0;
    }
    .category-badge {
        font-size: 11px;
        padding: 4px 8px;
        border-radius: 6px;
        background-color: #e9ecef;
        color: #495057;
        font-weight: bold;
        margin-bottom: 5px;
        display: inline-block;
    }
    .task-text { font-size: 19px; color: #2d3436; font-weight: 600; }
    .due-info { font-size: 13px; color: #636e72; margin-top: 4px; }
    .d-day-urgent { color: #d63031; font-weight: bold; }
    .d-day-safe { color: #0984e3; font-weight: bold; }
    .task-done { text-decoration: line-through; color: #b2bec3; }
    
    [data-testid="stCheckbox"] { padding-top: 15px; }
    [data-testid="stCheckbox"] > label > div:first-child { transform: scale(1.6); }
    </style>
    """, unsafe_allow_html=True)

# 2. 데이터 관리 함수
DB_FILE = "tasks.json"

def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_data(tasks):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=4)

# 데이터 초기화
if 'tasks' not in st.session_state:
    st.session_state.tasks = load_data()

# 3. D-Day 계산 함수
def get_time_remaining(due_str):
    try:
        now = datetime.now()
        due_dt = datetime.strptime(due_str, "%Y-%m-%d %H:%00")
        diff = due_dt - now
        
        if diff.total_seconds() < 0:
            return "⚠️ 시간 초과", "d-day-urgent"
        
        days = diff.days
        hours = diff.seconds // 3600
        
        if days > 0:
            return f"D-{days} {hours}시간 남음", "d-day-safe"
        elif hours <= 3:
            return f"🔥 마감 {hours}시간 전!", "d-day-urgent"
        else:
            return f"{hours}시간 남음", "d-day-safe"
    except:
        return "", ""

# --- 핵심 기능 함수 ---

def add_task():
    title = st.session_state.input_text
    category = st.session_state.input_cat
    due_date = st.session_state.input_date
    due_hour = st.session_state.input_hour
    
    if title:
        due_str = f"{due_date.strftime('%Y-%m-%d')} {due_hour}"
        st.session_state.tasks.append({
            'title': title, 'category': category, 'done': False, 'due': due_str
        })
        # 추가 후 즉시 정렬 및 저장
        sort_tasks()
        save_data(st.session_state.tasks)
        st.session_state.input_text = ""

def sort_tasks():
    # 1순위: 완료 여부 (미완료가 위로), 2순위: 마감 시간 (빠른 순)
    st.session_state.tasks.sort(key=lambda x: (x['done'], x['due']))

def delete_task(index):
    st.session_state.tasks.pop(index)
    save_data(st.session_state.tasks)
    st.rerun()

# --- UI 섹션 ---

st.title("My Smart Planner")

# 할 일 입력부
with st.container():
    c_cat, c_date, c_hour, c_input = st.columns([0.8, 0.9, 0.7, 1.8])
    with c_cat:
        st.selectbox("분류", ["AI전공", "디자인", "토익", "기타"], key="input_cat")
    with c_date:
        st.date_input("날짜", value=datetime.now(), key="input_date")
    with c_hour:
        hours = [f"{h:02d}:00" for h in range(24)]
        st.selectbox("시간", options=hours, index=12, key="input_hour")
    with c_input:
        st.text_input("할 일 입력 후 엔터", key="input_text", on_change=add_task)

st.write("")

# 목록 표시 전 자동 정렬 수행
sort_tasks()

# 할 일 목록 표시
for i, task in enumerate(st.session_state.tasks):
    time_text, time_class = get_time_remaining(task['due'])
    done_class = "task-done" if task['done'] else ""
    
    with st.container():
        col1, col2, col3 = st.columns([0.8, 7.5, 1.2])
        
        with col1:
            # 체크박스 상태 변경 시 정렬 및 저장
            if st.checkbox("", value=task['done'], key=f"chk_{i}"):
                if not task['done']:
                    task['done'] = True
                    sort_tasks()
                    save_data(st.session_state.tasks)
                    st.rerun()
            else:
                if task['done']:
                    task['done'] = False
                    sort_tasks()
                    save_data(st.session_state.tasks)
                    st.rerun()
        
        with col2:
            st.markdown(f'''
                <div class="task-card">
                    <div class="category-badge">{task['category']}</div>
                    <div class="task-text {done_class}">{task['title']}</div>
                    <div class="due-info">
                        📅 {task['due']} | <span class="{time_class}">{time_text}</span>
                    </div>
                </div>
            ''', unsafe_allow_html=True)
            
        with col3:
            if st.button("삭제", key=f"del_{i}"):
                delete_task(i)

# 하단 초기화
if st.session_state.tasks:
    st.write("---")
    if st.button("전체 데이터 초기화"):
        st.session_state.tasks = []
        if os.path.exists(DB_FILE):
            os.remove(DB_FILE)
        st.rerun()