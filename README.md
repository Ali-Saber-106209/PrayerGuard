# PrayerGuard

A Windows app that shows the prayer times offline and makes you step away from the computer at prayer time.

![logo](prayerguard_logo.png)

## What it does

- **Main window** with today's prayer times, a live countdown to the next prayer, and a Settings tab.
- **Offline:** times are calculated on your PC from your city's coordinates. No internet needed.
- **At each prayer time** (you can switch each prayer on or off):
  1. All windows are minimized and a beep plays.
  2. An always-on-top notification says **"It's <prayer> time"** with a 5-minute countdown.
  3. After 5 minutes the PC shuts down.
  4. If you turn the PC on again within 15 minutes, it shows a short message and shuts down again.
- **Runs in the background:** closing the window keeps it running in the taskbar. It can start automatically when you sign in.

## Requirements

- Windows 10 or 11
- Python 3.8 or newer from <https://www.python.org> (tick **"Add python.exe to PATH"** and keep **tcl/tk and IDLE** selected, which is the default)
- No extra packages

## Quick start

1. Put `prayerguard.py` in a permanent folder, e.g. `C:\PrayerGuard\`.
2. Start it: double-click `prayerguard.py`, or run
   ```
   python C:\PrayerGuard\prayerguard.py
   ```
3. Open the **Settings** tab, choose your city and calculation method, tick **"Start PrayerGuard when I sign in to Windows"**, and click **Save settings**.
4. Click **"Try a break now (no shutdown)"** to see exactly what a prayer break looks like. It never shuts the PC down.

## Settings tab

| Setting | Meaning |
|---|---|
| City / Latitude / Longitude | Pick a city, or type your own coordinates |
| Calculation method | Egyptian General Authority (default), Muslim World League, Umm al-Qura, Karachi, ISNA |
| Asr method | Standard (Shafi, Maliki, Hanbali) or Hanafi |
| Warning before shutdown | Minutes between the notification and shutdown (default 5) |
| PC off-limits after shutdown | Minutes the PC shuts down again if switched on (default 15) |
| Use 24-hour time | Switch between 12-hour and 24-hour display |
| Start when I sign in | Adds or removes the Windows startup entry |

The **Prayer break** checkboxes on the Today tab switch the shutdown on or off for each prayer (for example, untick Fajr). Settings are saved in `%APPDATA%\PrayerGuard\config.json`.

## Command line (optional)

| Command | What it does |
|---|---|
| `python prayerguard.py` | Open the app |
| `python prayerguard.py --minimized` | Start in the taskbar |
| `python prayerguard.py --times` | Print today's prayer times |
| `python prayerguard.py --test` | Show a break popup without shutting down |
| `python prayerguard.py --install` / `--uninstall` | Add or remove the Windows startup entry |

## Stop or uninstall

- Click **Quit** in the app to stop it for now.
- Untick **Start when I sign in** and save (or run `python prayerguard.py --uninstall`) to remove the startup entry.
- If the PC is in a lockout and keeps shutting down, use the 10-second message window to run `schtasks /delete /tn PrayerGuard /f`, or delete `%APPDATA%\PrayerGuard\state.json`.

## Good to know

- The shutdown uses `/f`, which closes apps **without saving**. Save your work when the notification appears.
- The 15-minute lockout uses the system clock, so changing the clock bypasses it.
- Prayer times use the PC's time zone. Make sure Windows has the right time zone and daylight-saving setting.
- Verify the times against your local mosque or calendar; methods can differ by a minute or two.
- A single copy runs at a time. Opening it again does nothing.

## Logo and icon

The logo is embedded in `prayerguard.py` and is used as the window and taskbar icon. Separate files are included: `prayerguard.ico`, `prayerguard_logo.png`, `prayerguard_logo.svg`.

Optional standalone `.exe` with the icon (needs `pip install pyinstaller`):

```
pyinstaller --onefile --noconsole --icon prayerguard.ico prayerguard.py
```

## Files

- `prayerguard.py` the program (logo embedded)
- `prayerguard.ico`, `prayerguard_logo.png`, `prayerguard_logo.svg` logo files
- `%APPDATA%\PrayerGuard\config.json` your settings
- `%APPDATA%\PrayerGuard\state.json` lockout end time and breaks already shown today
- `%APPDATA%\PrayerGuard\log.txt` errors, if any
