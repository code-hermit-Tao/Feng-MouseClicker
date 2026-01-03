import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from pynput import mouse, keyboard

class AutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("连点器")
        self.root.geometry("400x300")
        self.root.resizable(False, False)
        
        # 控制变量
        self.is_clicking = False
        self.click_thread = None
        self.listener = None
        
        # 创建界面
        self.create_widgets()
        
        # 快捷键监听
        self.setup_hotkeys()
        
    def create_widgets(self):
        # 标题
        title_label = tk.Label(self.root, text="连点器", font=("微软雅黑", 20, "bold"))
        title_label.pack(pady=10)
        
        # 点击间隔设置
        interval_frame = tk.Frame(self.root)
        interval_frame.pack(pady=10)
        
        tk.Label(interval_frame, text="点击间隔（毫秒）:", font=("微软雅黑", 10)).pack(side=tk.LEFT, padx=5)
        self.interval_var = tk.StringVar(value="100")
        interval_entry = tk.Entry(interval_frame, textvariable=self.interval_var, width=10, font=("微软雅黑", 10))
        interval_entry.pack(side=tk.LEFT, padx=5)
        
        # 点击次数设置
        count_frame = tk.Frame(self.root)
        count_frame.pack(pady=10)
        
        tk.Label(count_frame, text="点击次数（0=无限）:", font=("微软雅黑", 10)).pack(side=tk.LEFT, padx=5)
        self.count_var = tk.StringVar(value="0")
        count_entry = tk.Entry(count_frame, textvariable=self.count_var, width=10, font=("微软雅黑", 10))
        count_entry.pack(side=tk.LEFT, padx=5)
        
        # 按钮框架
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)
        
        self.start_button = tk.Button(
            button_frame, 
            text="开始 (F6)", 
            command=self.start_clicking,
            bg="#4CAF50",
            fg="white",
            font=("微软雅黑", 12, "bold"),
            width=12,
            height=2
        )
        self.start_button.pack(side=tk.LEFT, padx=10)
        
        self.stop_button = tk.Button(
            button_frame, 
            text="停止 (F7)", 
            command=self.stop_clicking,
            bg="#f44336",
            fg="white",
            font=("微软雅黑", 12, "bold"),
            width=12,
            height=2,
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=10)
        
        # 状态显示
        self.status_label = tk.Label(
            self.root, 
            text="状态: 未运行", 
            font=("微软雅黑", 10),
            fg="gray"
        )
        self.status_label.pack(pady=10)
        
        # 使用说明
        info_frame = tk.Frame(self.root)
        info_frame.pack(pady=10)
        
        info_text = tk.Text(
            info_frame,
            height=4,
            width=45,
            font=("微软雅黑", 8),
            wrap=tk.WORD,
            bg="#f0f0f0",
            relief=tk.FLAT
        )
        info_text.insert("1.0", "使用说明：\n1. 设置点击间隔和次数\n2. 点击开始或按F6开始连点\n3. 点击停止或按F7停止连点\n4. 点击次数设为0表示无限点击")
        info_text.config(state=tk.DISABLED)
        info_text.pack()
        
    def setup_hotkeys(self):
        """设置全局快捷键"""
        def on_press(key):
            try:
                if key == keyboard.Key.f6:
                    if not self.is_clicking:
                        self.root.after(0, self.start_clicking)
                elif key == keyboard.Key.f7:
                    if self.is_clicking:
                        self.root.after(0, self.stop_clicking)
            except:
                pass
        
        self.listener = keyboard.Listener(on_press=on_press)
        self.listener.start()
        
    def start_clicking(self):
        """开始点击"""
        try:
            interval = float(self.interval_var.get())
            if interval < 1:
                messagebox.showerror("错误", "点击间隔必须大于等于1毫秒！")
                return
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字！")
            return
        
        try:
            count = int(self.count_var.get())
            if count < 0:
                messagebox.showerror("错误", "点击次数必须大于等于0！")
                return
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字！")
            return
        
        self.is_clicking = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.status_label.config(text="状态: 运行中...", fg="green")
        
        # 在新线程中运行点击
        self.click_thread = threading.Thread(target=self.click_loop, args=(interval/1000, count), daemon=True)
        self.click_thread.start()
        
    def stop_clicking(self):
        """停止点击"""
        self.is_clicking = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="状态: 已停止", fg="red")
        
    def click_loop(self, interval, count):
        """点击循环"""
        mouse_controller = mouse.Controller()
        clicked = 0
        
        # 等待0.5秒，给用户时间移动鼠标到目标位置
        time.sleep(0.5)
        
        while self.is_clicking:
            mouse_controller.click(mouse.Button.left, 1)
            clicked += 1
            
            # 更新状态（在主线程中）
            if clicked % 10 == 0:
                status_text = f"状态: 运行中... (已点击 {clicked} 次)"
                self.root.after(0, lambda: self.status_label.config(text=status_text, fg="green"))
            
            # 如果设置了次数限制，检查是否达到
            if count > 0 and clicked >= count:
                self.root.after(0, self.stop_clicking)
                self.root.after(0, lambda: self.status_label.config(
                    text=f"状态: 已完成 (共点击 {clicked} 次)", 
                    fg="blue"
                ))
                break
            
            time.sleep(interval)
    
    def on_closing(self):
        """关闭窗口时的清理"""
        self.is_clicking = False
        if self.listener:
            self.listener.stop()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = AutoClicker(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()

