# Sky4you OS (based on ReactOS 0.4.16)

## Build the ISO (free, in the cloud)
1. Create a public repository on github.com.
2. Add `myos.json`, `rebrand.py`, `art.py` and `.github/workflows/build-os.yml`
   (on a phone: Add file > Create new file, type the full path, paste).
   `overlay/` is only needed for your own replacement files.
3. Open Actions > Build my OS > Run workflow. It can take an hour or more.
4. Download `my-os-iso` from the finished run.

## Try it
Use a virtual machine (VirtualBox, VMware or QEMU), 1 GB RAM, 8 GB disk.
bootcd.iso installs; livecd.iso runs without installing.
Don't install on a real PC with data you care about.

## Change things
| What | Where |
|---|---|
| Name | `myos.json` |
| Boot logo, wallpaper art (`art.py`) | `rebrand.py`, or your files in `overlay/` |
| Boot menu | `overlay/boot/bootdata/bootcd.ini` |
| Login and shutdown dialogs | `overlay/dll/win32/msgina/` |
| Taskbar and Start menu | `overlay/base/shell/explorer/` |
| Theme | `overlay/media/themes/` |

An overlay file replaces the whole file, so start from the ReactOS original.

ReactOS is mostly GPL-licensed. If you share your OS, keep the copyright
notices and publish your source.
