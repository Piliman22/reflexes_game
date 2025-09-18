import serial
import tkinter as tk
from tkinter import simpledialog, messagebox
import json
import re

SERIAL_PORT = 'COM4'
BAUD_RATE = 9600
JSON_FILE = "ranking.json"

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
        elif line.startswith("End of game"):
            break

def show_ranking():
    """ランキングを表示する関数"""
    try:
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = []

    if not data:
        ranking_text = "まだランキングはありません"
    else:
        # 平均でソート（速い順）
        sorted_data = sorted(data, key=lambda x: x["average"])
        ranking_text = "ランキング（名前と平均反応時間）:\n"
        for i, entry in enumerate(sorted_data):
            ranking_text += f"{i+1}位: {entry['name']} 平均: {entry['average']:.1f} ms\n"

    ranking_label.config(text=ranking_text)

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

def ask_for_name():
    global is_waiting_for_name
    name = simpledialog.askstring("名前の入力", "名前を入力してね:")
    if name:
        print(f"名前: {name} が登録されました")
        save_to_json(name, reaction_times)
        update_average_label()
        show_ranking()
    else:
        print("名前が入力されませんでした")

root = tk.Tk()
root.title("反射神経ゲーム")

average_label = tk.Label(root, text="平均反応時間: --- ms", font=("Arial", 14))
average_label.pack(pady=10)

start_button = tk.Button(root, text="ゲーム開始", command=start_game, font=("Arial", 16))
start_button.pack(pady=20)

ranking_label = tk.Label(root, text="ランキング（名前と平均反応時間）:\nまだランキングはありません", font=("Arial", 12), justify="left")
ranking_label.pack(pady=10)

show_ranking()  # 起動時にもランキング表示

root.mainloop()
