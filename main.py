import serial
import tkinter as tk
from tkinter import simpledialog, messagebox
import json
import re
import winsound

SERIAL_PORT = 'COM4'
BAUD_RATE = 9600
JSON_FILE = "ranking.json"
START_SOUND = "assets/start.wav"
FINISH_SOUND = "assets/finish.wav"
PUSH_SOUND = "assets/push.wav"

ser = serial.Serial(SERIAL_PORT, BAUD_RATE)
reaction_times = []
is_waiting_for_name = False  # 名前入力待ちかどうか

def save_to_json(name, times):
    """ランキングデータをjsonに保存する関数"""
    try:
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = []

    avg = sum(times) / len(times) if times else 0
    data.append({"name": name, "times": times, "average": avg})

    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("jsonに保存")

def read_from_arduino():
    """Arduinoから反応時間を読み取る関数"""
    while True:
        line = ser.readline().decode('utf-8').strip()
        if line.startswith("Round"):
            print(line)
            match = re.search(r"反応時間:\s*(\d+)\s*ms", line)
            if match:
                time = int(match.group(1))
                reaction_times.append(time)
                print(f"反応時間: {time} ms")
                try:
                    winsound.PlaySound(PUSH_SOUND, winsound.SND_FILENAME | winsound.SND_ASYNC)
                except Exception as e:
                    print("音の再生に失敗しました。", e)
            if "ペナルティ加算" in line:
                print("ペナルティが加算されました。")

        elif line.startswith("End of game"):
            try:
                winsound.PlaySound(FINISH_SOUND, winsound.SND_FILENAME | winsound.SND_ASYNC)
            except Exception as e:
                print("音の再生に失敗しました。", e)
            break

def show_ranking(selected_name=None):
    """ランキングを表示する関数（自動スクロール対応）"""
    try:
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = []

    # 平均でソート（速い順）
    sorted_data = sorted(data, key=lambda x: x["average"])
    # Canvas内のFrameをクリア
    for widget in ranking_frame.winfo_children():
        widget.destroy()

    if not sorted_data:
        tk.Label(ranking_frame, text="まだランキングはありません", font=("Arial", 12)).pack()
    else:
        for i, entry in enumerate(sorted_data):
            color = "hotpink" if selected_name and entry["name"] == selected_name else "black"
            tk.Label(
                ranking_frame,
                text=f"{i+1}位: {entry['name']} 平均: {entry['average']:.1f} ms",
                font=("Arial", 12),
                fg=color,
                anchor="w",
                width=40
            ).pack()

        # 自動スクロール
        def scroll():
            canvas.yview_scroll(1, "units")
            if canvas.yview()[1] < 1.0:
                root.after(100, scroll)
            else:
                canvas.yview_moveto(0)
        root.after(500, scroll)

    return sorted_data

def update_average_label():
    """平均反応時間をラベルに表示する関数"""
    if reaction_times:
        avg = sum(reaction_times) / len(reaction_times)
        average_label.config(text=f"平均反応時間: {avg:.1f} ms")
    else:
        average_label.config(text="平均反応時間: --- ms")

def send_restart():
    """Arduinoにrestartコマンドだけ送る関数"""
    ser.reset_input_buffer()
    ser.write(b'restart\n')
    try:
        winsound.PlaySound(START_SOUND, winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception as e:
        print("音の再生に失敗しました。", e)
    print("restartコマンドを送信")

def start_game():
    global reaction_times, is_waiting_for_name
    if is_waiting_for_name:
        print("名前入力待ち中です。ゲームを開始できません。")
        return
    reaction_times = []
    update_average_label()
    send_restart()
    read_from_arduino()
    is_waiting_for_name = True
    ask_for_name()
    is_waiting_for_name = False

def calculate_score(avg_time):
    """平均反応時間をスコアに変換する関数"""
    # 最大スコア100、最小スコア0
    max_time = 1000  # 反応時間が遅い場合（例: 1000ms）
    min_time = 200   # 反応時間が速い場合（例: 200ms）
    if avg_time <= min_time:
        return 100
    elif avg_time >= max_time:
        return 0
    else:
        return int(100 - (avg_time - min_time) * 100 / (max_time - min_time))

def get_grade(score):
    """スコアに応じた評価を返す関数"""
    if score >= 80:  # スコア80以上でA
        return "A"
    elif score >= 50:  # スコア50以上でB
        return "B"
    else:  # スコア50未満でC
        return "C"

def ask_for_name():
    global is_waiting_for_name
    name = simpledialog.askstring("名前の入力", "名前を入力してね:")
    if name:
        print(f"名前: {name} が登録されました")
        save_to_json(name, reaction_times)
        update_average_label()
        sorted_data = show_ranking(selected_name=name)
        # 自分の順位を探してポップアップ
        rank = next((i+1 for i, entry in enumerate(sorted_data) if entry["name"] == name), None)
        avg_time = sum(reaction_times) / len(reaction_times) if reaction_times else 0
        score = calculate_score(avg_time)
        grade = get_grade(score)
        if rank:
            messagebox.showinfo("順位発表", f"{name}さんの順位は {rank}位 です\nスコア: {score}\n評価: {grade}")
        else:
            messagebox.showinfo("順位発表", "順位が見つかりませんでした。スタッフに問い合わせてください。")
    else:
        print("名前が入力されませんでした")

root = tk.Tk()
root.title("反射神経ゲーム")

average_label = tk.Label(root, text="平均反応時間: --- ms", font=("Arial", 14))
average_label.pack(pady=10)

start_button = tk.Button(root, text="ゲーム開始", command=start_game, font=("Arial", 16))
start_button.pack(pady=20)

# ランキング表示部分（スクロール対応）
canvas = tk.Canvas(root, height=200)
ranking_frame = tk.Frame(canvas)
scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True, pady=10)
scrollbar.pack(side="right", fill="y")
canvas.create_window((0, 0), window=ranking_frame, anchor="nw")

def on_frame_configure(event):
    canvas.configure(scrollregion=canvas.bbox("all"))
ranking_frame.bind("<Configure>", on_frame_configure)

show_ranking()  # 起動時にもランキング表示

root.mainloop()
