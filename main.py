
import tkinter as tk
from tkinter import messagebox
import threading
import time
import queue
import pydirectinput

import pyautogui
from pynput import mouse, keyboard


# =====================================
# НАСТРОЙКИ
# =====================================

CLICK_INTERVAL = 5.0
AFTER_E_DELAY = 0.5

# Координаты для пресета 1920x1080
PRESET_COORDINATES = (238, 812)

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.01

BG = "#202124"
FG = "#ffffff"
GREEN = "#218c46"
RED = "#c0392b"
GRAY = "#55585e"
BLUE = "#3678c8"

events = queue.Queue()
stop_event = threading.Event()

selecting = False
running = False
locked = True
shift_pressed = False


# =====================================
# ОКНО
# =====================================

root = tk.Tk()
root.title("Rob Run Clicker")
root.geometry("390x550")
root.resizable(False, False)
root.configure(bg=BG)
root.attributes("-topmost", True)


title = tk.Label(
    root,
    text="Rob Run Clicker",
    font=("Segoe UI", 19, "bold"),
    bg=BG,
    fg=FG
)
title.pack(pady=(18, 15))


# =====================================
# КООРДИНАТЫ
# =====================================

coord_frame = tk.Frame(root, bg=BG)
coord_frame.pack(fill="x", padx=25)

header = tk.Frame(coord_frame, bg=BG)
header.pack(fill="x")

tk.Label(
    header,
    text="Координаты клика",
    font=("Segoe UI", 12, "bold"),
    bg=BG,
    fg=FG
).pack(side="left")


x_var = tk.StringVar()
y_var = tk.StringVar()

fields_frame = tk.Frame(coord_frame, bg=BG)
fields_frame.pack(pady=15)

entries = []

for label, variable in [("X", x_var), ("Y", y_var)]:
    frame = tk.Frame(fields_frame, bg=BG)
    frame.pack(side="left", padx=8)

    tk.Label(
        frame,
        text=label,
        bg=BG,
        fg=FG,
        font=("Segoe UI", 10)
    ).pack()

    entry = tk.Entry(
        frame,
        textvariable=variable,
        width=10,
        justify="center",
        font=("Segoe UI", 13),
        state="readonly",
        readonlybackground="#34363b",
        fg=FG
    )
    entry.pack()

    entries.append(entry)


# =====================================
# ПРОВЕРКА КООРДИНАТ
# =====================================

def coordinates_valid():
    try:
        x = int(x_var.get())
        y = int(y_var.get())

        width, height = pyautogui.size()

        return 0 <= x < width and 0 <= y < height

    except (ValueError, TypeError):
        return False


def update_buttons():
    if running:
        start_button.config(state="disabled", bg=GRAY)
        stop_button.config(state="normal", bg=RED)

    else:
        stop_button.config(state="disabled", bg=GRAY)

        if coordinates_valid() and not selecting:
            start_button.config(state="normal", bg=GREEN)
        else:
            start_button.config(state="disabled", bg=GRAY)


# =====================================
# ЗАМОК
# =====================================

def toggle_lock():
    global locked

    if running or selecting:
        return

    locked = not locked

    for entry in entries:
        entry.config(
            state="readonly" if locked else "normal"
        )

    lock_button.config(
        text="🔒" if locked else "🔓"
    )


lock_button = tk.Button(
    header,
    text="🔒",
    command=toggle_lock,
    bg=GRAY,
    fg=FG,
    relief="flat",
    font=("Segoe UI", 12),
    cursor="hand2",
    width=4
)
lock_button.pack(side="right")


# =====================================
# ПРЕСЕТ 1920x1080
# =====================================

def use_preset():
    if running or selecting:
        return

    x, y = PRESET_COORDINATES

    if x is None or y is None:
        messagebox.showinfo(
            "Координаты не заданы",
            "Впиши координаты в PRESET_COORDINATES в коде."
        )
        return

    x_var.set(str(x))
    y_var.set(str(y))

    status_label.config(
        text="Загружен пресет 1920x1080",
        fg="#65d68a"
    )

    update_buttons()


preset_button = tk.Button(
    root,
    text="1920 × 1080",
    command=use_preset,
    bg="#44474d",
    fg=FG,
    relief="flat",
    font=("Segoe UI", 11),
    cursor="hand2",
    height=2
)
preset_button.pack(fill="x", padx=30, pady=6)


# =====================================
# ВЫБОР КООРДИНАТ
# =====================================

def select_coordinates():
    global selecting

    if running or selecting:
        return

    selecting = True

    select_button.config(state="disabled")
    preset_button.config(state="disabled")

    status_label.config(
        text="Нажми ЛКМ на нужной точке",
        fg="#ffcc66"
    )

    update_buttons()
    root.iconify()


def save_coordinate(x, y):
    global selecting

    if not selecting:
        return

    x_var.set(str(int(x)))
    y_var.set(str(int(y)))

    selecting = False

    root.deiconify()
    root.lift()

    select_button.config(state="normal")
    preset_button.config(state="normal")

    status_label.config(
        text=f"Координаты сохранены: {x}, {y}",
        fg="#65d68a"
    )

    update_buttons()


# =====================================
# СЛУШАТЕЛЬ МЫШИ
# =====================================

def on_mouse_click(x, y, button, pressed):
    if selecting and pressed and button == mouse.Button.left:
        events.put(("coordinate", (x, y)))


mouse_listener = mouse.Listener(
    on_click=on_mouse_click
)
mouse_listener.start()


# =====================================
# SHIFT + ESC — ОСТАНОВКА
# =====================================

def on_key_press(key):
    global shift_pressed

    if key in (keyboard.Key.shift, keyboard.Key.shift_r):
        shift_pressed = True

    if key == keyboard.Key.esc and shift_pressed:
        events.put(("stop", None))


def on_key_release(key):
    global shift_pressed

    if key in (keyboard.Key.shift, keyboard.Key.shift_r):
        shift_pressed = False


keyboard_listener = keyboard.Listener(
    on_press=on_key_press,
    on_release=on_key_release
)
keyboard_listener.start()


# =====================================
# АВТОКЛИКЕР
# =====================================

def clicker_worker(x, y):
    try:
        while not stop_event.is_set():

            # Нажатие E
            # pyautogui.press("E")
            pydirectinput.keyDown("e")
            try:
                stop_event.wait(0.15)
            finally:
                pydirectinput.keyUp("e")

            if stop_event.is_set():
                break

            # Пауза 0.5 секунды
            if stop_event.wait(AFTER_E_DELAY):
                break

            # Клик ЛКМ по координатам
            pyautogui.click(x, y)

            # Следующий цикл через 5 секунд
            if stop_event.wait(CLICK_INTERVAL - AFTER_E_DELAY):
                break

    except pyautogui.FailSafeException:
        events.put(("error", "Аварийная остановка PyAutoGUI"))

    except Exception as exc:
        events.put(("error", str(exc)))

    finally:
        events.put(("finished", None))


# =====================================
# ЗАПУСК
# =====================================

def start_clicker():
    global running

    if running or not coordinates_valid():
        return

    x = int(x_var.get())
    y = int(y_var.get())

    running = True
    stop_event.clear()

    select_button.config(state="disabled")
    preset_button.config(state="disabled")
    lock_button.config(state="disabled")

    for entry in entries:
        entry.config(state="readonly")

    status_label.config(
        text="Автокликер работает...",
        fg="#65d68a"
    )

    update_buttons()

    threading.Thread(
        target=clicker_worker,
        args=(x, y),
        daemon=True
    ).start()


# =====================================
# ОСТАНОВКА
# =====================================

def stop_clicker():
    if running:
        stop_event.set()

        status_label.config(
            text="Остановка...",
            fg="#ffcc66"
        )


# =====================================
# ОБРАБОТКА СОБЫТИЙ
# =====================================

def process_events():
    global running

    try:
        while True:
            event, data = events.get_nowait()

            if event == "coordinate":
                save_coordinate(*data)

            elif event == "stop":
                stop_clicker()

            elif event == "finished":
                running = False

                select_button.config(state="normal")
                preset_button.config(state="normal")
                lock_button.config(state="normal")

                for entry in entries:
                    entry.config(
                        state="readonly" if locked else "normal"
                    )

                status_label.config(
                    text="Автокликер остановлен",
                    fg=FG
                )

                update_buttons()

            elif event == "error":
                status_label.config(
                    text=data,
                    fg="#ff7777"
                )

    except queue.Empty:
        pass

    root.after(30, process_events)


# =====================================
# КНОПКИ ИНТЕРФЕЙСА
# =====================================

select_button = tk.Button(
    root,
    text="Установить координаты",
    command=select_coordinates,
    bg=BLUE,
    fg=FG,
    relief="flat",
    font=("Segoe UI", 11),
    cursor="hand2",
    height=2
)
select_button.pack(fill="x", padx=30, pady=6)


status_label = tk.Label(
    root,
    text="Выбери координаты",
    bg=BG,
    fg="#aaaaaa",
    font=("Segoe UI", 9)
)
status_label.pack(pady=8)


# КНОПКА ЗАПУСКА

start_button = tk.Button(
    root,
    text="ЗАПУСТИТЬ",
    command=start_clicker,
    bg=GREEN,
    fg=FG,
    disabledforeground="#bbbbbb",
    font=("Segoe UI", 12, "bold"),
    relief="flat",
    height=2,
    state="disabled"
)
start_button.pack(fill="x", padx=30, pady=5)


# КНОПКА ОСТАНОВКИ

stop_button = tk.Button(
    root,
    text="ОСТАНОВИТЬ",
    command=stop_clicker,
    bg=GRAY,
    fg=FG,
    disabledforeground="#bbbbbb",
    font=("Segoe UI", 12, "bold"),
    relief="flat",
    height=2,
    state="disabled"
)
stop_button.pack(fill="x", padx=30, pady=5)


tk.Label(
    root,
    text="SHIFT + ESC — экстренная остановка",
    bg=BG,
    fg="#aaaaaa",
    font=("Segoe UI", 9)
).pack(pady=8)


# =====================================
# ОБНОВЛЕНИЕ ПРИ ИЗМЕНЕНИИ КООРДИНАТ
# =====================================

x_var.trace_add("write", lambda *_: update_buttons())
y_var.trace_add("write", lambda *_: update_buttons())


# =====================================
# ЗАКРЫТИЕ ПРИЛОЖЕНИЯ
# =====================================

def on_close():
    stop_event.set()

    mouse_listener.stop()
    keyboard_listener.stop()

    root.destroy()


root.protocol("WM_DELETE_WINDOW", on_close)

process_events()
root.mainloop()
