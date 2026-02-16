import streamlit as st
import random
from streamlit.components.v1 import html

st.set_page_config(page_title="漏网 Absence 游戏", layout="centered")
st.title("漏网 Absence 游戏")

# ===== UI 控制 =====
col1, col2 = st.columns(2)

rows = col1.number_input("行数", min_value=2, max_value=10, value=4)
cols = col2.number_input("列数", min_value=2, max_value=10, value=4)

flash_time = st.slider("闪烁时间（毫秒）", 200, 1500, 500, step=100)

# ===== 游戏状态 =====
if "running" not in st.session_state:
    st.session_state.running = False

# ===== 开始按钮 =====
if not st.session_state.running:
    if st.button("▶️ 开始游戏"):
        st.session_state.running = True

# ===== 游戏运行 =====
if st.session_state.running:

    n = rows * cols

    # 随机漏网格
    all_indices = list(range(n))
    missing_index = random.choice(all_indices)

    flash_indices = [i for i in all_indices if i != missing_index]
    random.shuffle(flash_indices)

    # ===== 生成 HTML =====
    cells_html = ""
    for i in range(n):
        cells_html += f'<div class="cell" id="cell{i}"></div>'

    html_code = f"""
    <style>
    .grid {{
      display: grid;
      grid-template-columns: repeat({cols}, 60px);
      grid-gap: 6px;
      justify-content: center;
      margin-top: 20px;
    }}
    .cell {{
      width: 60px;
      height: 60px;
      background-color: white;
      border: 2px solid black;
      cursor: pointer;
      transition: background-color 0.1s;
    }}
    </style>

    <div class="grid">
    {cells_html}
    </div>

    <script>
    const flash_indices = {flash_indices};
    const missing_index = {missing_index};
    const flash_time = {flash_time};

    let current = 0;

    function flashNext() {{
        if(current < flash_indices.length){{
            const idx = flash_indices[current];
            const cell = document.getElementById("cell" + idx);

            cell.style.backgroundColor = "red";

            setTimeout(() => {{
                cell.style.backgroundColor = "white";
                current++;
                flashNext();
            }}, flash_time);

        }} else {{
            // 闪烁结束，允许选择
            const missing_cell = document.getElementById("cell" + missing_index);
            missing_cell.dataset.correct = "true";
        }}
    }}

    flashNext();

    // ===== 点击选择 =====
    document.querySelectorAll(".cell").forEach(cell => {{
        cell.addEventListener("click", () => {{

            if(current < flash_indices.length) return; // 闪烁中不可选

            if(cell.dataset.correct === "true"){{
                alert("✅ 正确！你找到了漏网格！");
            }} else {{
                alert("❌ 错误！漏网格位置是 " + missing_index);
            }}

            // 通知 Streamlit 游戏结束
            window.parent.postMessage({{type: "GAME_OVER"}}, "*");
        }});
    }});
    </script>
    """

    html(html_code, height=rows * 70 + 80)

# ===== 接收游戏结束信号 =====
game_over = st.experimental_get_query_params().get("gameover")

# 简单方式：刷新后显示按钮
# 更复杂的可做组件通信，这里保持稳定

if st.session_state.running and st.button("🔁 结束本局 / 返回开始"):
    st.session_state.running = False
