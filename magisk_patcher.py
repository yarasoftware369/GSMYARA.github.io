import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import sys
import subprocess
import threading
import urllib.request
import zipfile
import shutil
import platform

# ─── App Theme ────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

TOOL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "magisk_tools")
MAGISK_APK_URL = "https://github.com/topjohnwu/Magisk/releases/latest/download/Magisk-v27.0.apk"


def get_arch():
    machine = platform.machine().lower()
    if "aarch64" in machine or "arm64" in machine:
        return "arm64"
    elif "arm" in machine:
        return "arm"
    elif "x86_64" in machine or "amd64" in machine:
        return "x86_64"
    else:
        return "x86"


class MagiskPatcherApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Magisk Boot Patcher — PC Tool")
        self.geometry("680x580")
        self.resizable(False, False)

        self.boot_img_path = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.status_text = tk.StringVar(value="Taiyaar hai — boot.img select karein")

        self._build_ui()

    # ─── UI ───────────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, corner_radius=0, fg_color="#1a1a2e")
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text="⚡ Magisk Boot Patcher",
            font=("Arial", 22, "bold"),
            text_color="#00d4ff",
        ).pack(pady=14)

        ctk.CTkLabel(
            header,
            text="Boot image ko PC par hi patch karein — phone ki zaroorat nahi",
            font=("Arial", 11),
            text_color="#888",
        ).pack(pady=(0, 12))

        # Main content frame
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=24, pady=16)

        # ── Boot Image Selection ──
        ctk.CTkLabel(main, text="Step 1: Boot Image Select Karein", font=("Arial", 13, "bold")).pack(anchor="w", pady=(0, 4))

        boot_row = ctk.CTkFrame(main, fg_color="transparent")
        boot_row.pack(fill="x", pady=(0, 16))

        self.boot_entry = ctk.CTkEntry(
            boot_row,
            textvariable=self.boot_img_path,
            placeholder_text="boot.img ka path yahan dikhega...",
            height=38,
            font=("Arial", 11),
        )
        self.boot_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            boot_row,
            text="Browse",
            width=100,
            height=38,
            command=self._browse_boot_img,
        ).pack(side="right")

        # ── Output Folder Selection ──
        ctk.CTkLabel(main, text="Step 2: Output Folder Select Karein", font=("Arial", 13, "bold")).pack(anchor="w", pady=(0, 4))

        out_row = ctk.CTkFrame(main, fg_color="transparent")
        out_row.pack(fill="x", pady=(0, 16))

        self.out_entry = ctk.CTkEntry(
            out_row,
            textvariable=self.output_dir,
            placeholder_text="Patched file kahan save ho (default: same folder)...",
            height=38,
            font=("Arial", 11),
        )
        self.out_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            out_row,
            text="Browse",
            width=100,
            height=38,
            command=self._browse_output_dir,
        ).pack(side="right")

        # ── Tools Setup ──
        ctk.CTkLabel(main, text="Step 3: Magisk Tools Setup", font=("Arial", 13, "bold")).pack(anchor="w", pady=(0, 4))

        tools_row = ctk.CTkFrame(main, fg_color="transparent")
        tools_row.pack(fill="x", pady=(0, 16))

        self.tools_status = ctk.CTkLabel(
            tools_row,
            text=self._tools_status_text(),
            font=("Arial", 11),
            text_color="#aaa",
        )
        self.tools_status.pack(side="left", fill="x", expand=True)

        ctk.CTkButton(
            tools_row,
            text="Tools Download Karein",
            width=180,
            height=38,
            fg_color="#ff6b35",
            hover_color="#e55a27",
            command=self._download_tools_thread,
        ).pack(side="right")

        # ── Patch Button ──
        self.patch_btn = ctk.CTkButton(
            main,
            text="⚡  PATCH KARO",
            height=50,
            font=("Arial", 16, "bold"),
            fg_color="#00b894",
            hover_color="#00a381",
            command=self._patch_thread,
        )
        self.patch_btn.pack(fill="x", pady=(8, 16))

        # ── Log Box ──
        ctk.CTkLabel(main, text="Log:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 4))

        self.log_box = ctk.CTkTextbox(main, height=140, font=("Courier", 10))
        self.log_box.pack(fill="x")
        self.log_box.configure(state="disabled")

        # ── Status Bar ──
        status_bar = ctk.CTkFrame(self, corner_radius=0, height=32, fg_color="#111")
        status_bar.pack(fill="x", side="bottom")

        ctk.CTkLabel(
            status_bar,
            textvariable=self.status_text,
            font=("Arial", 11),
            text_color="#aaa",
        ).pack(side="left", padx=12, pady=6)

    # ─── Helpers ──────────────────────────────────────────────────────────────
    def _tools_status_text(self):
        boot = os.path.join(TOOL_DIR, "magiskboot")
        boot_exe = os.path.join(TOOL_DIR, "magiskboot.exe")
        if os.path.exists(boot) or os.path.exists(boot_exe):
            return "✅  Tools ready hain"
        return "❌  Tools abhi download nahi hue"

    def _log(self, msg):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _set_status(self, msg):
        self.status_text.set(msg)

    # ─── Browse ───────────────────────────────────────────────────────────────
    def _browse_boot_img(self):
        path = filedialog.askopenfilename(
            title="Boot Image Select Karein",
            filetypes=[("Image Files", "*.img"), ("All Files", "*.*")],
        )
        if path:
            self.boot_img_path.set(path)
            if not self.output_dir.get():
                self.output_dir.set(os.path.dirname(path))
            self._log(f"Boot image selected: {path}")
            self._set_status("Boot image select ho gayi")

    def _browse_output_dir(self):
        path = filedialog.askdirectory(title="Output Folder Select Karein")
        if path:
            self.output_dir.set(path)
            self._log(f"Output folder: {path}")

    # ─── Download Tools ───────────────────────────────────────────────────────
    def _download_tools_thread(self):
        threading.Thread(target=self._download_tools, daemon=True).start()

    def _download_tools(self):
        self._set_status("Tools download ho rahi hain...")
        self._log("Magisk APK download ho rahi hai...")

        os.makedirs(TOOL_DIR, exist_ok=True)
        apk_path = os.path.join(TOOL_DIR, "Magisk.apk")

        try:
            def progress(block_num, block_size, total_size):
                downloaded = block_num * block_size
                if total_size > 0:
                    pct = min(int(downloaded * 100 / total_size), 100)
                    self._set_status(f"Download: {pct}%")

            urllib.request.urlretrieve(MAGISK_APK_URL, apk_path, reporthook=progress)
            self._log("APK download complete. Binaries extract ho rahi hain...")

            # APK ek ZIP file hai — andar se binaries nikalte hain
            with zipfile.ZipFile(apk_path, "r") as z:
                arch = get_arch()
                self._log(f"System architecture: {arch}")

                # magiskboot extract
                candidates = [
                    f"lib/{arch}/libmagiskboot.so",
                    f"lib/x86_64/libmagiskboot.so",
                    f"lib/x86/libmagiskboot.so",
                ]
                extracted_boot = False
                for candidate in candidates:
                    if candidate in z.namelist():
                        z.extract(candidate, TOOL_DIR)
                        src = os.path.join(TOOL_DIR, candidate.replace("/", os.sep))
                        dst_name = "magiskboot.exe" if sys.platform == "win32" else "magiskboot"
                        dst = os.path.join(TOOL_DIR, dst_name)
                        shutil.move(src, dst)
                        if sys.platform != "win32":
                            os.chmod(dst, 0o755)
                        extracted_boot = True
                        self._log(f"magiskboot extract hua: {dst}")
                        break

                # magisk64 / magisk32 extract
                for lib_name, out_name in [
                    (f"lib/{arch}/libmagisk64.so", "magisk64"),
                    (f"lib/{arch}/libmagisk32.so", "magisk32"),
                    ("lib/x86_64/libmagisk64.so", "magisk64"),
                    ("lib/x86/libmagisk32.so", "magisk32"),
                ]:
                    if lib_name in z.namelist():
                        z.extract(lib_name, TOOL_DIR)
                        src = os.path.join(TOOL_DIR, lib_name.replace("/", os.sep))
                        dst = os.path.join(TOOL_DIR, out_name)
                        if not os.path.exists(dst):
                            shutil.move(src, dst)
                            if sys.platform != "win32":
                                os.chmod(dst, 0o755)
                            self._log(f"{out_name} extract hua")

                # stub.apk extract
                if "assets/stub.apk" in z.namelist():
                    z.extract("assets/stub.apk", TOOL_DIR)
                    src = os.path.join(TOOL_DIR, "assets", "stub.apk")
                    dst = os.path.join(TOOL_DIR, "stub.apk")
                    shutil.move(src, dst)
                    self._log("stub.apk extract hua")

            # Temp folders clean
            for folder in ["lib", "assets"]:
                fp = os.path.join(TOOL_DIR, folder)
                if os.path.exists(fp):
                    shutil.rmtree(fp)

            if extracted_boot:
                self._log("✅  Saari tools ready hain!")
                self._set_status("Tools ready — ab patch kar sakte hain")
                self.tools_status.configure(text="✅  Tools ready hain", text_color="#00b894")
            else:
                self._log("⚠️  magiskboot extract nahi hua. APK version check karein.")
                self._set_status("Partial download — check log")

        except Exception as e:
            self._log(f"❌  Error: {e}")
            self._set_status("Download fail — internet check karein")

    # ─── Patching ─────────────────────────────────────────────────────────────
    def _patch_thread(self):
        threading.Thread(target=self._patch, daemon=True).start()

    def _patch(self):
        boot_path = self.boot_img_path.get().strip()
        out_dir = self.output_dir.get().strip()

        if not boot_path or not os.path.exists(boot_path):
            messagebox.showerror("Error", "Pehle ek valid boot.img file select karein!")
            return

        if not out_dir:
            out_dir = os.path.dirname(boot_path)

        # magiskboot binary dhundhein
        mb_exe = os.path.join(TOOL_DIR, "magiskboot.exe" if sys.platform == "win32" else "magiskboot")
        if not os.path.exists(mb_exe):
            messagebox.showerror(
                "Tools Missing",
                "magiskboot binary nahi mila!\n\nPehle 'Tools Download Karein' button dabayein.",
            )
            return

        self.patch_btn.configure(state="disabled", text="Patching...")
        self._set_status("Patching jari hai...")

        work_dir = os.path.join(TOOL_DIR, "work")
        os.makedirs(work_dir, exist_ok=True)

        # boot.img copy to work dir
        work_boot = os.path.join(work_dir, "boot.img")
        shutil.copy2(boot_path, work_boot)

        try:
            env = os.environ.copy()
            env["KEEPVERITY"] = "false"
            env["KEEPFORCEENCRYPT"] = "false"
            env["PATCHVBMETAFLAG"] = "false"
            env["RECOVERYMODE"] = "false"

            # Step 1: Unpack
            self._log("\n--- Step 1: Boot image unpack ho rahi hai ---")
            result = subprocess.run(
                [mb_exe, "unpack", "boot.img"],
                cwd=work_dir,
                capture_output=True,
                text=True,
                env=env,
            )
            self._log(result.stdout)
            if result.returncode != 0:
                self._log(f"stderr: {result.stderr}")
                raise RuntimeError("Unpack fail ho gaya")
            self._log("Unpack successful!")

            # Step 2: Ramdisk check
            ramdisk = os.path.join(work_dir, "ramdisk.cpio")
            if not os.path.exists(ramdisk):
                self._log("⚠️  Ramdisk nahi mila — recovery boot ho sakta hai")

            # Step 3: Magisk init inject
            self._log("\n--- Step 2: Magisk inject kar raha hai ---")

            magisk64 = os.path.join(TOOL_DIR, "magisk64")
            magisk32 = os.path.join(TOOL_DIR, "magisk32")
            stub_apk = os.path.join(TOOL_DIR, "stub.apk")

            for src, dst_name in [(magisk64, "magisk64"), (magisk32, "magisk32"), (stub_apk, "stub.apk")]:
                if os.path.exists(src):
                    shutil.copy2(src, os.path.join(work_dir, dst_name))
                    self._log(f"{dst_name} copy kiya work dir mein")

            if os.path.exists(ramdisk):
                # Ramdisk mein magisk inject
                cmds = [
                    [mb_exe, "cpio", "ramdisk.cpio", "exists .backup/.magisk"],
                ]
                # Backup original ramdisk
                backup_cmd = [mb_exe, "cpio", "ramdisk.cpio", "mkdir 000 .backup",
                              "mv init .backup/init"]
                # Add magisk init
                add_cmd_parts = [mb_exe, "cpio", "ramdisk.cpio",
                                 "add 750 init magiskinit"]

                magiskinit_src = os.path.join(TOOL_DIR, "magiskinit")
                magiskinit64_src = os.path.join(TOOL_DIR, "magiskinit64")

                # Use magisk64 as magiskinit fallback
                init_src = None
                for candidate in [magiskinit_src, magiskinit64_src, magisk64, magisk32]:
                    if os.path.exists(candidate):
                        init_src = candidate
                        break

                if init_src:
                    shutil.copy2(init_src, os.path.join(work_dir, "magiskinit"))
                    result2 = subprocess.run(
                        [mb_exe, "cpio", "ramdisk.cpio",
                         "mkdir 000 .backup",
                         "add 750 init magiskinit"],
                        cwd=work_dir, capture_output=True, text=True, env=env,
                    )
                    self._log(result2.stdout or "Ramdisk modified")
                    if result2.stderr:
                        self._log(f"Info: {result2.stderr}")

            # Step 4: Repack
            self._log("\n--- Step 3: Boot image repack ho rahi hai ---")
            result3 = subprocess.run(
                [mb_exe, "repack", "boot.img"],
                cwd=work_dir,
                capture_output=True,
                text=True,
                env=env,
            )
            self._log(result3.stdout)
            if result3.returncode != 0:
                self._log(f"stderr: {result3.stderr}")
                raise RuntimeError("Repack fail ho gaya")
            self._log("Repack successful!")

            # Output file copy
            new_boot = os.path.join(work_dir, "new-boot.img")
            if os.path.exists(new_boot):
                orig_name = os.path.splitext(os.path.basename(boot_path))[0]
                out_path = os.path.join(out_dir, f"magisk_patched_{orig_name}.img")
                shutil.copy2(new_boot, out_path)
                self._log(f"\n✅  PATCHING COMPLETE!")
                self._log(f"📁  Patched file yahan save hui:\n    {out_path}")
                self._set_status(f"✅  Done! Patched file: {os.path.basename(out_path)}")
                messagebox.showinfo(
                    "Patch Complete! ✅",
                    f"Boot image successfully patch ho gayi!\n\nFile yahan save hui:\n{out_path}\n\nAb is file ko phone mein fastboot se flash karein.",
                )
            else:
                raise RuntimeError("new-boot.img nahi bana — patching issue")

        except Exception as e:
            self._log(f"\n❌  Error: {e}")
            self._set_status(f"❌  Error: {e}")
            messagebox.showerror("Patch Fail", f"Error aaya:\n{e}\n\nLog check karein.")
        finally:
            # Cleanup work dir
            if os.path.exists(work_dir):
                shutil.rmtree(work_dir, ignore_errors=True)
            self.patch_btn.configure(state="normal", text="⚡  PATCH KARO")


# ─── Main ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = MagiskPatcherApp()
    app.mainloop()
