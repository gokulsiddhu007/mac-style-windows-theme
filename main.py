"""Mac Style for Windows - safe Mac-like look, no system patching.
Wallpaper gradients generated locally (no Apple assets), dock-like launcher,
light/dark app theme, restore original wallpaper."""
import os, sys, ctypes, subprocess, json
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageDraw

APP_DIR = os.path.join(os.path.expanduser("~"), ".mac_style_windows")
os.makedirs(APP_DIR, exist_ok=True)
STATE = os.path.join(APP_DIR, "state.json")

WALLPAPERS = {
    "Sonoma Gradient": [(255,140,90),(190,80,180),(60,80,220)],
    "Ocean Blue": [(20,120,220),(30,200,220),(140,240,220)],
    "Sunset Pink": [(255,120,150),(255,170,90),(255,220,150)],
    "Forest Green": [(20,90,60),(40,160,90),(170,230,150)],
    "Midnight Dark": [(10,10,40),(40,30,90),(90,60,160)],
    "Light Pearl": [(240,240,250),(210,220,245),(180,200,235)],
}

def gradient_image(colors, w=1920, h=1080):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        if t < 0.5:
            a, b, u = colors[0], colors[1], t*2
        else:
            a, b, u = colors[1], colors[2], (t-0.5)*2
        c = tuple(int(a[i] + (b[i]-a[i])*u) for i in range(3))
        d.line([(0,y),(w,y)], fill=c)
    # soft circles, abstract
    for cx, cy, r, col in [(w*0.75,h*0.3,320,colors[2]),(w*0.2,h*0.8,260,colors[0])]:
        overlay = Image.new("RGB",(w,h),col)
        mask = Image.new("L",(w,h),0)
        ImageDraw.Draw(mask).ellipse([cx-r,cy-r,cx+r,cy+r],fill=70)
        img = Image.composite(overlay,img,mask)
    return img

def get_wallpaper():
    try:
        buf = ctypes.create_unicode_buffer(512)
        ctypes.windll.user32.SystemParametersInfoW(0x0073, 512, buf, 0)
        return buf.value
    except Exception:
        return ""

def set_wallpaper(path):
    ctypes.windll.user32.SystemParametersInfoW(0x0014, 0, path, 0x01|0x02)

def save_original():
    if not os.path.exists(STATE):
        with open(STATE,"w") as f: json.dump({"original": get_wallpaper()}, f)

class Dock(tk.Toplevel):
    APPS = [("🌐","Browser","https://www.google.com"),("📁","Files","explorer.exe"),
            ("📝","Notepad","notepad.exe"),("🧮","Calc","calc.exe"),
            ("🎨","Paint","mspaint.exe"),("⚙️","Settings","ms-settings:")]
    def __init__(self, master, dark):
        super().__init__(master)
        self.overrideredirect(True); self.attributes("-topmost", True)
        bg = "#2b2b2e" if dark else "#f2f2f7"
        self.configure(bg=bg)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = 520, 76
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{sh-h-48}")
        for icon, name, target in self.APPS:
            b = tk.Button(self, text=f"{icon}\n{name}", bg=bg, fg="white" if dark else "black",
                          bd=0, font=("Segoe UI",9), command=lambda t=target: self.launch(t))
            b.pack(side="left", expand=True, fill="both", padx=4, pady=6)
        tk.Button(self, text="✕", bg=bg, fg="red", bd=0, command=self.destroy).pack(side="right")
    def launch(self, target):
        try:
            if target.startswith("http") or target.startswith("ms-"): os.startfile(target)
            else: subprocess.Popen(target)
        except Exception as e: messagebox.showerror("Dock", str(e))

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mac Style for Windows"); self.geometry("560x520"); self.dark=False; self.dock=None
        self.apply_theme()
        tk.Label(self, text="Mac Style for Windows", font=("Segoe UI",20,"bold"), bg=self.bg, fg=self.fg).pack(pady=14)
        tk.Label(self, text="Safe Mac-like look. No system files changed.", bg=self.bg, fg=self.fg).pack()
        tk.Label(self, text="Choose wallpaper:", bg=self.bg, fg=self.fg, font=("Segoe UI",12,"bold")).pack(pady=(16,6))
        for name in WALLPAPERS:
            tk.Button(self, text=name, width=34, command=lambda n=name: self.apply_wallpaper(n)).pack(pady=3)
        tk.Button(self, text="Show / Hide Dock", width=34, command=self.toggle_dock).pack(pady=(14,3))
        tk.Button(self, text="Light / Dark app theme", width=34, command=self.toggle_theme).pack(pady=3)
        tk.Button(self, text="Restore original wallpaper", width=34, command=self.restore).pack(pady=3)
        self.status = tk.Label(self, text="", bg=self.bg, fg=self.fg); self.status.pack(pady=10)
    def apply_theme(self):
        self.bg = "#1c1c1e" if self.dark else "#f5f5f7"
        self.fg = "white" if self.dark else "black"
        self.configure(bg=self.bg)
    def toggle_theme(self):
        self.dark = not self.dark; self.apply_theme()
        for w in self.winfo_children():
            try: w.configure(bg=self.bg, fg=self.fg)
            except Exception: pass
    def apply_wallpaper(self, name):
        save_original()
        path = os.path.join(APP_DIR, name.replace(" ","_")+".bmp")
        gradient_image(WALLPAPERS[name]).save(path)
        set_wallpaper(path); self.status.config(text=f"Wallpaper applied: {name}")
    def restore(self):
        try:
            orig = json.load(open(STATE)).get("original","")
            if orig: set_wallpaper(orig); self.status.config(text="Original wallpaper restored")
            else: self.status.config(text="No original saved yet")
        except Exception: self.status.config(text="No original saved yet")
    def toggle_dock(self):
        if self.dock and self.dock.winfo_exists(): self.dock.destroy(); self.dock=None
        else: self.dock = Dock(self, self.dark)

if __name__ == "__main__":
    App().mainloop()
