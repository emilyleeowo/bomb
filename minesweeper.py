# 踩地雷網頁小遊戲（使用 Streamlit）
# 執行方式：streamlit run minesweeper.py

import streamlit as st
import random

# ===== 遊戲設定（想改難度就改這三個數字）=====
ROWS = 8      # 幾列
COLS = 8      # 幾行
MINES = 10    # 地雷數量


# ===== 開始新遊戲：把所有資料重設 =====
def new_game():
    mines = []      # 記錄每格有沒有地雷（1 = 有地雷，0 = 沒有）
    revealed = []   # 記錄每格有沒有被打開（True / False）
    flags = []      # 記錄每格有沒有插旗子（True / False）

    # 先做出 ROWS x COLS 的空棋盤
    for r in range(ROWS):
        mines.append([0] * COLS)
        revealed.append([False] * COLS)
        flags.append([False] * COLS)

    # 隨機放地雷，直到放滿 MINES 顆
    count = 0
    while count < MINES:
        r = random.randint(0, ROWS - 1)
        c = random.randint(0, COLS - 1)
        if mines[r][c] == 0:      # 這格還沒有地雷才放
            mines[r][c] = 1
            count = count + 1

    # 把資料存到 session_state（網頁重新整理時資料才不會消失）
    st.session_state.mines = mines
    st.session_state.revealed = revealed
    st.session_state.flags = flags
    st.session_state.game_over = False   # 是否踩到地雷
    st.session_state.win = False         # 是否獲勝


# ===== 計算某一格周圍 8 格有幾顆地雷 =====
def count_around(r, c):
    total = 0
    for dr in [-1, 0, 1]:            # 上一列、同一列、下一列
        for dc in [-1, 0, 1]:        # 左一行、同一行、右一行
            nr = r + dr
            nc = c + dc
            # 要確認沒有超出棋盤邊界
            if nr >= 0 and nr < ROWS and nc >= 0 and nc < COLS:
                total = total + st.session_state.mines[nr][nc]
    return total


# ===== 打開一格；如果周圍沒有地雷，就自動打開旁邊的格子 =====
def reveal(r, c):
    # 超出邊界就結束
    if r < 0 or r >= ROWS or c < 0 or c >= COLS:
        return
    # 已經打開過就結束
    if st.session_state.revealed[r][c]:
        return
    # 插了旗子的格子不能打開
    if st.session_state.flags[r][c]:
        return

    st.session_state.revealed[r][c] = True

    # 周圍 0 顆地雷時，把周圍 8 格也打開（自己呼叫自己，叫做遞迴）
    if count_around(r, c) == 0:
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                reveal(r + dr, c + dc)


# ===== 檢查是否獲勝：所有「沒有地雷」的格子都打開就贏了 =====
def check_win():
    for r in range(ROWS):
        for c in range(COLS):
            if st.session_state.mines[r][c] == 0 and not st.session_state.revealed[r][c]:
                return False   # 還有安全格沒打開
    return True


# ===== 決定每一格要顯示什麼文字 =====
def get_label(r, c):
    # 遊戲結束後，把所有地雷顯示出來
    if st.session_state.game_over and st.session_state.mines[r][c] == 1:
        return "💣"
    # 已經打開的格子：顯示周圍地雷數
    if st.session_state.revealed[r][c]:
        n = count_around(r, c)
        if n == 0:
            return "▫️"
        return str(n)
    # 有插旗子
    if st.session_state.flags[r][c]:
        return "🚩"
    # 還沒打開
    return "⬜"


# ===== 主程式從這裡開始 =====

st.title("💣 踩地雷")

# 遊戲說明：放在可以展開／收合的區塊裡（expanded=True 代表一開始就展開）
with st.expander("📖 遊戲說明", expanded=True):
    st.write("**目標：** 打開所有沒有地雷的格子，就算獲勝。")
    st.write("**玩法：**")
    st.write("1. 選擇「挖開」模式，點一格就會把它打開。")
    st.write("2. 數字代表這一格周圍 8 格裡有幾顆地雷。")
    st.write("3. 如果周圍沒有地雷（▫️），會自動打開旁邊的格子。")
    st.write("4. 覺得某格有地雷時，切換到「插旗」模式再點它，就會插上 🚩（再點一次可以拔掉）。")
    st.write("5. 插了旗子的格子不能被挖開，要先拔掉旗子。")
    st.write("6. 如果點到地雷 💣，遊戲就結束了。")
    st.write("**符號：** ⬜ 還沒打開　🚩 旗子　💣 地雷　▫️ 周圍沒有地雷")
    st.write("想重來的話，按最下面的「重新開始」。")

# 第一次進網頁時，session_state 裡還沒有資料，要先開始新遊戲
if "mines" not in st.session_state:
    new_game()

# 選擇操作模式：挖開 或 插旗
mode = st.radio("操作模式", ["挖開", "插旗"], horizontal=True)

# 計算剩下幾顆地雷（地雷總數 - 已插旗數）
flag_count = 0
for r in range(ROWS):
    for c in range(COLS):
        if st.session_state.flags[r][c]:
            flag_count = flag_count + 1
st.write("剩餘地雷數：", MINES - flag_count)

# 顯示遊戲結果
if st.session_state.game_over:
    st.error("💥 你踩到地雷了，遊戲結束！")
if st.session_state.win:
    st.success("🎉 恭喜你獲勝！")

# 畫出棋盤：一列一列畫，每一列有 COLS 個按鈕
for r in range(ROWS):
    cols = st.columns(COLS)
    for c in range(COLS):
        # 遊戲結束，或這格已經打開，按鈕就不能再按（disabled）
        locked = st.session_state.game_over or st.session_state.win or st.session_state.revealed[r][c]

        # 畫按鈕；如果被按下，st.button 會回傳 True
        clicked = cols[c].button(get_label(r, c), key="cell_" + str(r) + "_" + str(c), disabled=locked)

        if clicked:
            if mode == "插旗":
                # 插旗模式：有旗子就拔掉，沒有就插上
                st.session_state.flags[r][c] = not st.session_state.flags[r][c]
            else:
                # 挖開模式
                if st.session_state.flags[r][c]:
                    pass   # 有旗子的格子不能挖，什麼都不做
                elif st.session_state.mines[r][c] == 1:
                    st.session_state.game_over = True   # 踩到地雷
                else:
                    reveal(r, c)
                    if check_win():
                        st.session_state.win = True
            st.rerun()   # 重新整理畫面，才會看到最新的棋盤

# 重新開始按鈕
if st.button("🔄 重新開始"):
    new_game()
    st.rerun()
