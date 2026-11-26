import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pyautogui
import datetime
import os
import threading
import time
from pynput import keyboard
from PIL import ImageGrab


class SelectionOverlay:
    def __init__(self, on_complete):
        self.on_complete = on_complete
        self.start_x = 0
        self.start_y = 0
        self.current_rect = None
        
        self.root = tk.Tk()
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        self.root.configure(cursor='cross')
        
        self._set_icon()
        
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        
        self.root.attributes('-alpha', 0.3)
        self.root.configure(bg='black')
        
        self.canvas = tk.Canvas(self.root, bg='black', highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.root.attributes('-alpha', 0.0)
        self.canvas.configure(bg='black')
        self.root.attributes('-alpha', 0.3)
        
        self.canvas.create_text(
            self.screen_width // 2, 50,
            text="Выделите область мышью. ESC - отмена.",
            fill='white', font=('Arial', 16, 'bold')
        )
        
        self.canvas.bind('<Button-1>', self.on_press)
        self.canvas.bind('<B1-Motion>', self.on_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)
        self.root.bind('<Escape>', lambda e: self.cancel())
        
    def _set_icon(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        ico_path = os.path.join(script_dir, "icons", "icon.ico")
        png_path = os.path.join(script_dir, "icons", "icon.png")
        try:
            if os.name == 'nt' and os.path.exists(ico_path):
                self.root.iconbitmap(ico_path)
            elif os.path.exists(png_path):
                icon = tk.PhotoImage(file=png_path)
                self.root.iconphoto(True, icon)
        except Exception as e:
            print(f"Не удалось установить иконку overlay: {e}")
        
    def on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        if self.current_rect:
            self.canvas.delete(self.current_rect)
            
    def on_drag(self, event):
        if self.current_rect:
            self.canvas.delete(self.current_rect)
        self.current_rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, event.x, event.y,
            outline='#FF3B30', width=2, dash=(4, 4)
        )
        
    def on_release(self, event):
        end_x = event.x
        end_y = event.y
        
        x1 = min(self.start_x, end_x)
        y1 = min(self.start_y, end_y)
        x2 = max(self.start_x, end_x)
        y2 = max(self.start_y, end_y)
        
        if x2 - x1 < 10 or y2 - y1 < 10:
            self.cancel()
            return
            
        self.root.destroy()
        self.on_complete((x1, y1, x2, y2))
        
    def cancel(self):
        self.root.destroy()
        self.on_complete(None)
        
    def run(self):
        self.root.mainloop()


class ScreenshotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Скриншотер")
        self.root.geometry("420x300")
        self.root.resizable(False, False)
        
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.save_dir = os.path.join(script_dir, "screenshots")
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

        self._set_icon()
        self.setup_ui()
        self.setup_hotkey()

    def _set_icon(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        ico_path = os.path.join(script_dir, "icons", "icon.ico")
        png_path = os.path.join(script_dir, "icons", "icon.png")
        
        try:
            if os.name == 'nt' and os.path.exists(ico_path):
                self.root.iconbitmap(ico_path)
                print(f"✅ Иконка загружена: {ico_path}")
            elif os.path.exists(png_path):
                icon = tk.PhotoImage(file=png_path)
                self.root.iconphoto(True, icon)
                print(f"✅ Иконка загружена: {png_path}")
            else:
                print("⚠️ Иконка не найдена, используется стандартная")
        except Exception as e:
            print(f"⚠️ Не удалось установить иконку: {e}")

    def setup_ui(self):
        title_label = ttk.Label(
            self.root, 
            text="📸 Скриншотер", 
            font=('Arial', 16, 'bold')
        )
        title_label.pack(pady=10)

        hotkey_label = ttk.Label(
            self.root, 
            text="Горячая клавиша: ` (тильда/ё)",
            font=('Arial', 12, 'bold'),
            foreground="#00D084"
        )
        hotkey_label.pack(pady=5)

        folder_frame = ttk.Frame(self.root)
        folder_frame.pack(pady=5, fill=tk.X, padx=20)

        self.folder_var = tk.StringVar(value=f"Папка: {self.save_dir}")
        self.folder_label = ttk.Label(
            folder_frame, 
            textvariable=self.folder_var, 
            wraplength=300, 
            foreground="gray",
            font=('Arial', 9)
        )
        self.folder_label.pack(side=tk.LEFT)

        ttk.Button(folder_frame, text="Открыть", command=self.open_folder).pack(side=tk.RIGHT)

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=15)

        ttk.Button(btn_frame, text="Выбрать область", command=self.select_area).grid(row=0, column=0, padx=10)
        ttk.Button(btn_frame, text="Весь экран", command=self.full_screen).grid(row=0, column=1, padx=10)

        self.status_var = tk.StringVar(value="Готов к работе. Нажмите ` для захвата области.")
        status_label = ttk.Label(
            self.root, 
            textvariable=self.status_var, 
            foreground="#00D084",
            font=('Arial', 9)
        )
        status_label.pack(side=tk.BOTTOM, pady=10)

    def setup_hotkey(self):
        def on_press(key):
            try:
                if hasattr(key, 'vk') and key.vk == 192:
                    self.root.after(0, self.select_area)
                if hasattr(key, 'char') and key.char in ('`', 'ё', 'Ё', '~'):
                    self.root.after(0, self.select_area)
            except Exception as e:
                print(f"Hotkey error: {e}")

        self.listener = keyboard.Listener(on_press=on_press)
        self.listener.start()

    def open_folder(self):
        if os.path.exists(self.save_dir):
            os.startfile(self.save_dir)
        else:
            messagebox.showwarning("Папка не найдена", f"Папка {self.save_dir} не существует")

    def select_area(self):
        self.status_var.set("Выберите область на экране...")
        
        def on_selection_complete(bbox):
            if bbox is None:
                self.status_var.set("Выбор отменён")
                return
            self.capture_area(bbox)

        self.root.withdraw()
        self.root.update()
        self.root.after(100, lambda: self._run_overlay(on_selection_complete))

    def _run_overlay(self, callback):
        overlay = SelectionOverlay(callback)
        overlay.run()
        self.root.deiconify()

    def capture_area(self, bbox):
        self.status_var.set("Сохранение...")
        
        try:
            screenshot = ImageGrab.grab(bbox=bbox)
            
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            filename = f"area_{timestamp}.png"
            filepath = os.path.join(self.save_dir, filename)
            
            screenshot.save(filepath)
            self.status_var.set(f"Сохранено: {filename}")
            messagebox.showinfo("Успех", f"Скриншот области сохранён:\n{filepath}")
        except Exception as e:
            self.status_var.set("Ошибка!")
            messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{e}")

    def full_screen(self):
        self.status_var.set("Захват всего экрана...")
        self.root.withdraw()
        self.root.update()
        
        def capture():
            time.sleep(0.3)
            try:
                screenshot = pyautogui.screenshot()
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                filename = f"full_{timestamp}.png"
                filepath = os.path.join(self.save_dir, filename)
                screenshot.save(filepath)
                
                self.root.after(0, lambda: self.root.deiconify())
                self.root.after(0, lambda: self.status_var.set(f"Сохранено: {filename}"))
                self.root.after(0, lambda: messagebox.showinfo("Успех", f"Скриншот сохранён:\n{filepath}"))
            except Exception as e:
                self.root.after(0, lambda: self.root.deiconify())
                self.root.after(0, lambda: self.status_var.set("Ошибка!"))
                self.root.after(0, lambda: messagebox.showerror("Ошибка", str(e)))

        threading.Thread(target=capture, daemon=True).start()

    def on_closing(self):
        if hasattr(self, 'listener'):
            self.listener.stop()
        self.root.destroy()


if __name__ == "__main__":
    pyautogui.FAILSAFE = False
    
    root = tk.Tk()
    app = ScreenshotApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()