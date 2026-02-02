import os
import hashlib
import winreg
import shutil
import ctypes
from pathlib import Path

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def find_from_uninstall():
    results = []
    keys = [
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
        r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
    ]

    for key_path in keys:
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as key:
                for i in range(winreg.QueryInfoKey(key)[0]):
                    try:
                        sub = winreg.OpenKey(key, winreg.EnumKey(key, i))
                        name = winreg.QueryValueEx(sub, "DisplayName")[0]
                        if "notepad++" in name.lower():
                            install = winreg.QueryValueEx(sub, "InstallLocation")[0]
                            exe = os.path.join(install, "notepad++.exe")
                            if os.path.exists(exe):
                                results.append(exe)
                    except:
                        pass
        except:
            pass
    return results

def find_from_app_paths():
    paths = []
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\notepad++.exe"
        ) as key:
            exe = winreg.QueryValueEx(key, "")[0]
            if os.path.exists(exe):
                paths.append(exe)
    except:
        pass
    return paths

def find_from_start_menu():
    results = []
    start_dirs = [
        Path(os.environ.get("PROGRAMDATA", "")) / "Microsoft/Windows/Start Menu",
        Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu"
    ]

    for base in start_dirs:
        if not base.exists():
            continue
        for lnk in base.rglob("*.lnk"):
            try:
                import pythoncom
                from win32com.shell import shell
                shortcut = pythoncom.CoCreateInstance(
                    shell.CLSID_ShellLink, None,
                    pythoncom.CLSCTX_INPROC_SERVER,
                    shell.IID_IShellLink
                )
                shortcut.QueryInterface(pythoncom.IID_IPersistFile).Load(str(lnk))
                path, _ = shortcut.GetPath(shell.SLGP_RAWPATH)
                if path and path.lower().endswith("notepad++.exe"):
                    results.append(path)
            except:
                pass
    return results

def main():
    found = set()
    found.update(find_from_uninstall())
    found.update(find_from_app_paths())
    found.update(find_from_start_menu())

    if not found:
        print("Notepad++ not found on this system.")
        return

    for exe in found:
        print("\nFound Notepad++")
        print(f" File name : {os.path.basename(exe)}")
        print(f" Path      : {exe}")
        print(f" SHA-256   : {sha256_file(exe)}")

        choice = input("\nDelete this installation? (yes/no): ").strip().lower()
        if choice == "yes":
            try:
                shutil.rmtree(os.path.dirname(exe))
                print("Deleted.")
            except Exception as e:
                print(f"Delete failed: {e}")
        else:
            print("Skipped.")

if __name__ == "__main__":
    main()
