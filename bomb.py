import tkinter as tk
import random

# Для каждого цвета храним обычный и затемнённый оттенки.
colors = {
    "красный": ("#FF414D", "#A42C39"), "синий": ("#3895FF", "#255BA6"),
    "зелёный": ("#30E88B", "#168456"), "жёлтый": ("#FFDF38", "#AC911C"),
    "фиолетовый": ("#AC72FF", "#7546AB"), "оранжевый": ("#FF862B", "#B45518"),
    "белый": ("#FFFFFF", "#9CAABC"), "розовый": ("#FF73CE", "#B44187")
}
order = ["первый", "второй", "третий", "четвёртый", "пятый"]
bg, panel, blue = "#111827", "#1F2937", "#3B82F6"
red, green, white = "#FF3B3B", "#4ADE80", "#FFFFFF"
timer_id = flash_id = None

def make_instruction(i):
    choices = [f"{wires[i]} провод"]
    if level >= 2:
        choices.append(f"провод №{i + 1}")
    if level >= 4:
        choices.append(f"{order[i]} провод сверху")
        choices.append(f"{order[4 - i]} провод снизу")
    # Меняем окончание цвета соседа: синий → синим, красный → красным.
    if level >= 7 and i < 4:
        choices.append(f"провод над {wires[i + 1][:-1]}м")
    if level >= 7 and i > 0:
        choices.append(f"провод под {wires[i - 1][:-1]}м")
    return "Перережьте " + random.choice(choices) + "."

def draw_wires():
    board.delete("all")
    for i, name in enumerate(wires):
        y = 20 + i * 40
        bright, dark = colors[name]
        board.create_text(28, y, text=i + 1, fill=white, font=("Consolas", -20, "bold"))
        parts = [(64, 512)]
        if i in sequence[:step]:
            parts = [(64, 273), (303, 512)]
            bright = dark
        for start, end in parts:
            board.create_line(start, y, end, y, width=16, fill="#080E18")
            board.create_line(start, y, end, y, width=12, fill=bright)
            board.create_line(start, y-3, end, y-3, width=2, fill=white, stipple="gray50")
        for x in (64, 512):
            board.create_rectangle(x-12, y-12, x+12, y+12, fill="#64748B", outline=bg)
            board.create_rectangle(x-9, y-9, x+9, y+6, fill="#CBD5E1", outline="")
            board.create_line(x-5, y, x+5, y-4, fill="#475569", width=3)

def update_instruction():
    screen.delete("task")
    for i, instruction in enumerate(instructions):
        y = 240 + 28 * i
        color = "#AABCD2"
        if i == step:
            screen.create_rectangle(38, y-13, 562, y+13, fill="#144536", outline="", tags="task")
            color = green
        mark = "✓" if i < step else f"{i + 1}."
        screen.create_text(50, y, text=f"{mark}   {instruction}", fill=color, anchor="w",
                           font=("Segoe UI", -17, "bold"), tags="task")
    screen.itemconfig(progress, text=f"{step} / {len(sequence)}")

def flash():
    global flash_id
    if flash_id:
        root.after_cancel(flash_id)
    board.config(bg="#8B2332")
    flash_id = root.after(200, lambda: board.config(bg=panel))

def cut_wire(i):
    global step, lives
    if not playing or i in sequence[:step]:
        return
    if i != sequence[step]:
        lives -= 1
        screen.itemconfig(hearts, text="♥ " * lives + "♡ " * (3 - lives))
        screen.itemconfig(status, text="Неверный провод!", fill=red)
        flash()
        if lives == 0:
            game_over()
        return
    step += 1
    draw_wires()
    update_instruction()
    screen.itemconfig(status, text="Верно! Продолжайте.", fill=green)
    if step == len(sequence):
        win()

# Один и тот же таймер отвечает за отсчёт и переход к новому уровню.
def timer(blink=False):
    global timer_id, time_left
    if blink:
        screen.itemconfig(clock, fill="#79232B")
        timer_id = root.after(500, timer)
        return
    time_left -= 1
    screen.itemconfig(clock, text=f"00:{time_left:02}", fill=red)
    if time_left == 0:
        game_over()
    elif time_left <= 5:
        timer_id = root.after(500, timer, True)
    else:
        timer_id = root.after(1000, timer)

def stop():
    global playing
    playing = False
    board.config(cursor="")
    if timer_id:
        root.after_cancel(timer_id)
    if flash_id:
        root.after_cancel(flash_id)

def win():
    global timer_id
    stop()
    board.config(bg="#145338")
    screen.itemconfig(clock, fill=green)
    screen.itemconfig(status, text="ОБЕЗВРЕЖЕНО!", fill=green)
    timer_id = root.after(1500, new_level)

def game_over():
    stop()
    flash()
    screen.itemconfig(clock, text="БУМ!", fill=red)
    screen.itemconfig(status, text=f"Уровень {level}  •  Попробуйте ещё раз", fill=red)

def new_level():
    global level, time_left, step, playing, wires, sequence, instructions, timer_id
    level += 1
    time_left = max(10, 30 - (level - 1) * 2)
    steps = min(5, 2 + (level - 1) // 2)
    wires = random.sample(list(colors), 5)
    sequence = random.sample(range(5), steps)
    instructions = [make_instruction(i) for i in sequence]
    step = 0
    playing = True
    board.config(bg=panel, cursor="hand2")
    screen.itemconfig(stage, text=f"УРОВЕНЬ  {level}")
    screen.itemconfig(clock, text=f"00:{time_left:02}", fill=red)
    screen.itemconfig(status, text="Выберите провод по инструкции", fill=white)
    draw_wires()
    update_instruction()
    timer_id = root.after(1000, timer)

def restart():
    global level, lives
    stop()
    level, lives = 0, 3
    screen.itemconfig(hearts, text="♥ " * lives)
    new_level()

# Окно и электронная панель. Размеры шрифтов указаны в пикселях.
root = tk.Tk()
root.title("Обезвредь бомбу")
root.resizable(False, False)
screen = tk.Canvas(root, width=600, height=700, bg=bg, highlightthickness=0)
screen.pack()

def label(x, y, size, color, text="", anchor="center"):
    return screen.create_text(x, y, text=text, fill=color, anchor=anchor,
                              font=("Segoe UI", -size, "bold"))

label(300, 30, 30, white, "ОБЕЗВРЕДЬ БОМБУ")
stage = label(26, 69, 18, "#75ACFF", anchor="w")
hearts = label(580, 67, 29, red, anchor="e")
screen.create_rectangle(24, 92, 576, 181, fill="black", outline="#37465C", width=2)
clock = screen.create_text(300, 136, font=("Consolas", -70, "bold"), fill=red)
screen.create_rectangle(24, 194, 576, 372, fill=panel, outline="")
label(48, 211, 14, green, "ПОРЯДОК ОТКЛЮЧЕНИЯ", "w")
progress = label(550, 211, 15, green, anchor="e")
board = tk.Canvas(root, width=552, height=200, highlightthickness=0)
board.place(x=24, y=385)
board.bind("<Button-1>", lambda event: cut_wire(event.y // 40))
status = label(300, 611, 20, white)
button = tk.Button(root, text="Начать заново", command=restart, bg=blue, fg=white,
                   font=("Segoe UI", -18, "bold"), relief="flat", cursor="hand2",
                   activebackground="#2563EB", activeforeground=white)
button.place(x=24, y=640, width=552, height=46)
restart()
root.mainloop()
