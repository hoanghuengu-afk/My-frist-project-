import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json, os, threading, asyncio, tempfile, shutil
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = APP_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

EDGE_VOICES = {
    "Nữ - Mỹ": "en-US-JennyNeural",
    "Nam - Mỹ": "en-US-GuyNeural",
    "Nữ - Anh": "en-GB-SoniaNeural",
    "Nam - Anh": "en-GB-RyanNeural",
    "Nữ - Úc": "en-AU-NatashaNeural",
    "Nam - Úc": "en-AU-WilliamNeural",
}

class Task:
    def __init__(self, name="Task 1", instruction="", content="", voice="Nữ - Mỹ",
                 rate=0, repeat=1, pause=3):
        self.name = name
        self.instruction = instruction
        self.content = content
        self.voice = voice
        self.rate = rate
        self.repeat = repeat
        self.pause = pause

    def to_dict(self):
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, data):
        allowed = {k: data[k] for k in cls().__dict__.keys() if k in data}
        return cls(**allowed)

class ListeningMaker(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("English Listening Maker")
        self.geometry("1280x800")
        self.minsize(1000, 650)
        self.configure(bg="#F3F6FB")
        self.tasks = [Task()]
        self.current = 0
        self.project_path = None
        self._build_style()
        self._build_ui()
        self._load_task(0)

    def _build_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=36, font=("Segoe UI", 10),
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("TCombobox", padding=6)
        style.configure("TProgressbar", thickness=10)

    def _build_ui(self):
        header = tk.Frame(self, bg="#173B70", height=64)
        header.pack(fill="x")
        tk.Label(header, text="♫  ENGLISH LISTENING MAKER",
                 bg="#173B70", fg="white", font=("Segoe UI", 17, "bold")).pack(side="left", padx=22, pady=14)
        tk.Label(header, text="Công cụ tạo bài nghe tiếng Anh",
                 bg="#173B70", fg="#DCEBFF", font=("Segoe UI", 10)).pack(side="right", padx=22)

        toolbar = tk.Frame(self, bg="white", height=48)
        toolbar.pack(fill="x")
        self._toolbar_btn(toolbar, "Dự án mới", self.new_project)
        self._toolbar_btn(toolbar, "Mở dự án", self.open_project)
        self._toolbar_btn(toolbar, "Lưu dự án", self.save_project)
        self._toolbar_btn(toolbar, "Xuất tất cả Task", self.export_all)

        body = tk.Frame(self, bg="#F3F6FB")
        body.pack(fill="both", expand=True, padx=12, pady=12)

        # Sidebar
        left = tk.Frame(body, bg="white", width=205, highlightbackground="#DCE3ED", highlightthickness=1)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)
        tk.Label(left, text="DANH SÁCH TASK", bg="white", fg="#173B70",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=14, pady=(16, 10))
        self.task_list = tk.Listbox(left, font=("Segoe UI", 10), bd=0, highlightthickness=0,
                                    selectbackground="#DCEBFF", selectforeground="#173B70",
                                    activestyle="none")
        self.task_list.pack(fill="both", expand=True, padx=8)
        self.task_list.bind("<<ListboxSelect>>", self.on_select_task)
        row = tk.Frame(left, bg="white")
        row.pack(fill="x", padx=8, pady=10)
        self._small_btn(row, "+ Thêm", self.add_task)
        self._small_btn(row, "Xóa", self.delete_task)
        self._small_btn(row, "Đổi tên", self.rename_task)
        self._refresh_task_list()

        # Center editor
        center = tk.Frame(body, bg="white", highlightbackground="#DCE3ED", highlightthickness=1)
        center.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(center, text="BIÊN TẬP NỘI DUNG", bg="white", fg="#173B70",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(16, 10))

        tk.Label(center, text="Nhiệm vụ / Instruction (có thể tự chỉnh sửa)",
                 bg="white", fg="#334155", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=16)
        self.instruction = tk.Text(center, height=5, wrap="word", font=("Segoe UI", 11),
                                   relief="solid", bd=1, padx=10, pady=8)
        self.instruction.pack(fill="x", padx=16, pady=(6, 14))

        tk.Label(center, text="Nội dung hội thoại / bài nghe",
                 bg="white", fg="#334155", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=16)
        self.content = tk.Text(center, wrap="word", font=("Segoe UI", 11),
                               relief="solid", bd=1, padx=10, pady=8)
        self.content.pack(fill="both", expand=True, padx=16, pady=(6, 14))

        preview_row = tk.Frame(center, bg="white")
        preview_row.pack(fill="x", padx=16, pady=(0, 14))
        self._action_btn(preview_row, "Nghe thử toàn bộ", self.preview_task, "#E8F1FF", "#173B70")
        self._action_btn(preview_row, "Tạo MP3 Task này", self.export_current, "#1769AA", "white")

        # Right settings
        right = tk.Frame(body, bg="white", width=260, highlightbackground="#DCE3ED", highlightthickness=1)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        tk.Label(right, text="CÀI ĐẶT GIỌNG ĐỌC", bg="white", fg="#173B70",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=14, pady=(16, 14))

        tk.Label(right, text="Chế độ đọc", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14)
        self.mode = tk.StringVar(value="Online TTS")
        ttk.Combobox(right, textvariable=self.mode, values=["Online TTS", "Offline TTS"],
                     state="readonly").pack(fill="x", padx=14, pady=(5, 12))

        tk.Label(right, text="Giọng đọc", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14)
        self.voice = tk.StringVar(value="Nữ - Mỹ")
        ttk.Combobox(right, textvariable=self.voice, values=list(EDGE_VOICES.keys()),
                     state="readonly").pack(fill="x", padx=14, pady=(5, 12))

        tk.Label(right, text="Tốc độ đọc", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14)
        self.rate = tk.IntVar(value=0)
        tk.Scale(right, from_=-40, to=40, orient="horizontal", variable=self.rate,
                 bg="white", highlightthickness=0, troughcolor="#DCEBFF").pack(fill="x", padx=10)

        tk.Label(right, text="Số lần đọc nội dung", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14, pady=(8, 0))
        self.repeat = tk.IntVar(value=1)
        ttk.Spinbox(right, from_=1, to=5, textvariable=self.repeat, width=8).pack(anchor="w", padx=14, pady=5)

        tk.Label(right, text="Nghỉ giữa các phần (giây)", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14, pady=(8, 0))
        self.pause = tk.IntVar(value=3)
        ttk.Spinbox(right, from_=0, to=60, textvariable=self.pause, width=8).pack(anchor="w", padx=14, pady=5)

        tk.Label(right, text="Ghi chú", bg="white", fg="#64748B",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=14, pady=(18, 4))
        tk.Label(right, text="Online cần Internet.\nOffline cần cài pyttsx3 và giọng hệ thống.\nMP3 cần FFmpeg.",
                 bg="white", fg="#64748B", justify="left", font=("Segoe UI", 9)).pack(anchor="w", padx=14)

        # Footer
        footer = tk.Frame(self, bg="#E8EEF6", height=42)
        footer.pack(fill="x", side="bottom")
        self.status = tk.StringVar(value="Sẵn sàng")
        tk.Label(footer, textvariable=self.status, bg="#E8EEF6", fg="#334155",
                 font=("Segoe UI", 9)).pack(side="left", padx=14, pady=8)
        self.progress = ttk.Progressbar(footer, mode="indeterminate", length=180)
        self.progress.pack(side="right", padx=14, pady=9)

    def _toolbar_btn(self, parent, text, command):
        tk.Button(parent, text=text, command=command, bg="white", fg="#173B70",
                  relief="flat", padx=14, pady=8, font=("Segoe UI", 9, "bold"),
                  activebackground="#E8F1FF").pack(side="left", padx=3, pady=3)

    def _small_btn(self, parent, text, command):
        tk.Button(parent, text=text, command=command, bg="#E8F1FF", fg="#173B70",
                  relief="flat", padx=7, pady=6, font=("Segoe UI", 8, "bold")).pack(side="left", expand=True, fill="x", padx=2)

    def _action_btn(self, parent, text, command, bg, fg):
        tk.Button(parent, text=text, command=command, bg=bg, fg=fg, relief="flat",
                  padx=12, pady=9, font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))

    def _refresh_task_list(self):
        self.task_list.delete(0, tk.END)
        for i, task in enumerate(self.tasks):
            self.task_list.insert(tk.END, f"{i+1:02d}. {task.name}")
        if self.tasks:
            self.task_list.selection_set(self.current)

    def _capture_task(self):
        if not self.tasks:
            return
        task = self.tasks[self.current]
        task.instruction = self.instruction.get("1.0", "end-1c")
        task.content = self.content.get("1.0", "end-1c")
        task.voice = self.voice.get()
        task.rate = int(self.rate.get())
        task.repeat = max(1, int(self.repeat.get()))
        task.pause = max(0, int(self.pause.get()))

    def _load_task(self, index):
        self.current = index
        task = self.tasks[index]
        self.instruction.delete("1.0", tk.END)
        self.instruction.insert("1.0", task.instruction)
        self.content.delete("1.0", tk.END)
        self.content.insert("1.0", task.content)
        self.voice.set(task.voice)
        self.rate.set(task.rate)
        self.repeat.set(task.repeat)
        self.pause.set(task.pause)
        self._refresh_task_list()

    def on_select_task(self, _event=None):
        selection = self.task_list.curselection()
        if not selection:
            return
        self._capture_task()
        self._load_task(selection[0])

    def add_task(self):
        self._capture_task()
        self.tasks.append(Task(name=f"Task {len(self.tasks)+1}"))
        self._load_task(len(self.tasks)-1)

    def delete_task(self):
        if len(self.tasks) <= 1:
            messagebox.showinfo("Thông báo", "Dự án cần có ít nhất một Task.")
            return
        del self.tasks[self.current]
        self._load_task(max(0, self.current-1))

    def rename_task(self):
        from tkinter.simpledialog import askstring
        name = askstring("Đổi tên Task", "Nhập tên mới:", initialvalue=self.tasks[self.current].name)
        if name and name.strip():
            self.tasks[self.current].name = name.strip()
            self._refresh_task_list()

    def new_project(self):
        if not messagebox.askyesno("Dự án mới", "Tạo dự án mới? Nội dung chưa lưu sẽ bị thay thế."):
            return
        self.tasks = [Task()]
        self.project_path = None
        self._load_task(0)
        self.status.set("Đã tạo dự án mới")

    def save_project(self):
        self._capture_task()
        path = self.project_path or filedialog.asksaveasfilename(
            defaultextension=".elm", filetypes=[("English Listening Maker", "*.elm"), ("JSON", "*.json")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"app": "English Listening Maker", "version": 1,
                           "tasks": [t.to_dict() for t in self.tasks]}, f, ensure_ascii=False, indent=2)
            self.project_path = path
            self.status.set(f"Đã lưu: {Path(path).name}")
        except Exception as e:
            messagebox.showerror("Lỗi lưu dự án", str(e))

    def open_project(self):
        path = filedialog.askopenfilename(filetypes=[("English Listening Maker", "*.elm *.json"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            loaded = [Task.from_dict(x) for x in data.get("tasks", [])]
            if not loaded:
                raise ValueError("Dự án không có Task hợp lệ.")
            self.tasks = loaded
            self.project_path = path
            self._load_task(0)
            self.status.set(f"Đã mở: {Path(path).name}")
        except Exception as e:
            messagebox.showerror("Lỗi mở dự án", str(e))

    def _build_segments(self, task):
        segments = []
        if task.instruction.strip():
            segments.append(("instruction", task.instruction.strip()))
        if task.content.strip():
            for n in range(task.repeat):
                if n > 0 and task.pause:
                    segments.append(("silence", task.pause))
                segments.append(("content", task.content.strip()))
        return segments

    def _run_job(self, job, label):
        self.status.set(label)
        self.progress.start(10)
        def worker():
            try:
                result = job()
                self.after(0, lambda: self._job_done(result, None))
            except Exception as exc:
                self.after(0, lambda err=str(exc): self._job_done(None, err))
        threading.Thread(target=worker, daemon=True).start()

    def _job_done(self, result, error):
        self.progress.stop()
        if error:
            self.status.set("Đã xảy ra lỗi")
            messagebox.showerror("Không thể tạo audio", error)
        else:
            self.status.set("Hoàn thành")
            if result:
                messagebox.showinfo("Hoàn thành", f"Đã tạo file:\n{result}")

    def export_current(self):
        self._capture_task()
        task = self.tasks[self.current]
        if not task.instruction.strip() and not task.content.strip():
            messagebox.showwarning("Thiếu nội dung", "Hãy nhập nhiệm vụ hoặc nội dung bài nghe.")
            return
        path = filedialog.asksaveasfilename(initialdir=str(OUTPUT_DIR),
            initialfile=f"Task_{self.current+1:02d}.mp3", defaultextension=".mp3",
            filetypes=[("MP3 audio", "*.mp3"), ("WAV audio", "*.wav")])
        if not path:
            return
        mode = self.mode.get()
        self._run_job(lambda: self._render_task(task, path, mode), "Đang tạo audio cho Task...")

    def export_all(self):
        self._capture_task()
        if not any(t.instruction.strip() or t.content.strip() for t in self.tasks):
            messagebox.showwarning("Thiếu nội dung", "Chưa có nội dung để xuất.")
            return
        path = filedialog.asksaveasfilename(initialdir=str(OUTPUT_DIR),
            initialfile="Listening_Test.mp3", defaultextension=".mp3",
            filetypes=[("MP3 audio", "*.mp3"), ("WAV audio", "*.wav")])
        if not path:
            return
        mode = self.mode.get()
        tasks = [Task.from_dict(t.to_dict()) for t in self.tasks]
        self._run_job(lambda: self._render_all(tasks, path, mode), "Đang ghép toàn bộ Task...")

    def preview_task(self):
        self._capture_task()
        task = self.tasks[self.current]
        if not task.instruction.strip() and not task.content.strip():
            messagebox.showwarning("Thiếu nội dung", "Hãy nhập nội dung trước khi nghe thử.")
            return
        # Preview is rendered to a temporary file; open it with the OS default player.
        mode = self.mode.get()
        def job():
            ext = ".mp3" if mode == "Online TTS" else ".wav"
            fd, path = tempfile.mkstemp(suffix=ext)
            os.close(fd)
            self._render_task(task, path, mode)
            os.startfile(path)
            return path
        self._run_job(job, "Đang tạo bản nghe thử...")

    def _render_task(self, task, output_path, mode):
        segments = self._build_segments(task)
        if not segments:
            raise ValueError("Task không có nội dung.")
        if mode == "Online TTS":
            return self._render_online(segments, task, output_path)
        return self._render_offline(segments, task, output_path)

    def _render_online(self, segments, task, output_path):
        try:
            import edge_tts
        except ImportError:
            raise RuntimeError("Chưa cài Edge TTS. Hãy chạy install_requirements.bat hoặc: pip install edge-tts")
        from pydub import AudioSegment
        voice = EDGE_VOICES.get(task.voice, EDGE_VOICES["Nữ - Mỹ"])
        rate = f"{task.rate:+d}%"
        combined = AudioSegment.empty()
        async def make():
            nonlocal combined
            for kind, value in segments:
                if kind == "silence":
                    combined += AudioSegment.silent(duration=int(value*1000))
                else:
                    fd, tmp = tempfile.mkstemp(suffix=".mp3")
                    os.close(fd)
                    try:
                        communicate = edge_tts.Communicate(value, voice, rate=rate)
                        await communicate.save(tmp)
                        combined += AudioSegment.from_file(tmp, format="mp3")
                    finally:
                        if os.path.exists(tmp):
                            os.remove(tmp)
        asyncio.run(make())
        fmt = Path(output_path).suffix.lower().lstrip(".")
        if fmt == "wav":
            combined.export(output_path, format="wav")
        else:
            combined.export(output_path, format="mp3", bitrate="192k")
        return output_path

    def _render_offline(self, segments, task, output_path):
        try:
            import pyttsx3
        except ImportError:
            raise RuntimeError("Chưa cài pyttsx3. Hãy chạy install_requirements.bat.")
        from pydub import AudioSegment
        temp_files = []
        combined = AudioSegment.empty()
        try:
            for kind, value in segments:
                if kind == "silence":
                    combined += AudioSegment.silent(duration=int(value*1000))
                    continue
                fd, tmp = tempfile.mkstemp(suffix=".wav")
                os.close(fd)
                engine = pyttsx3.init()
                engine.setProperty("rate", max(100, min(250, 175 + task.rate)))
                engine.save_to_file(value, tmp)
                engine.runAndWait()
                engine.stop()
                temp_files.append(tmp)
                combined += AudioSegment.from_wav(tmp)
            fmt = Path(output_path).suffix.lower().lstrip(".")
            if fmt == "mp3":
                combined.export(output_path, format="mp3", bitrate="192k")
            else:
                combined.export(output_path, format="wav")
            return output_path
        finally:
            for tmp in temp_files:
                try: os.remove(tmp)
                except OSError: pass

if __name__ == "__main__":
    app = ListeningMaker()
    app.mainloop()
