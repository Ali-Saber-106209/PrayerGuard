# PrayerGuard

Publisher: **Ali Saber AbdelHamid**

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

## Install

1. Run **`PrayerGuard_Setup.exe`** and follow the wizard.
2. Choose the options (all optional): **start when I sign in to Windows** (ticked by default) and **desktop shortcut**.
3. Tick **"Open PrayerGuard now"** on the last page.

That's it. Python is included in the setup, so **nothing else needs to be installed**. It installs for the current user only (no administrator rights), adds a Start Menu entry with the PrayerGuard icon, and uninstalls from **Windows Settings > Apps**.

Requirements: Windows 10 or 11 (64-bit).

Windows SmartScreen may show "Windows protected your PC" / "Unknown publisher" because the setup is not code-signed. Click **More info**, then **Run anyway**. The publisher name (Ali Saber AbdelHamid) is stored in the file's Properties > Details tab and in Windows Settings > Apps, but only a code-signing certificate makes Windows show it as a verified publisher (see below).

### Making Windows trust the setup (code signing)

Windows only treats a publisher as trusted when the file is digitally signed with a certificate issued to that name. A name written in the file's properties is not enough. Options:

- **Microsoft Artifact Signing (formerly Trusted Signing):** low monthly cost; needs identity verification for an individual or company.
- **Code-signing certificate** from a certificate authority (for example Sectigo, DigiCert, SSL.com): roughly 100 to 400 USD per year. An EV certificate removes the SmartScreen warning immediately; a standard (OV) certificate builds reputation over time.
- **SignPath Foundation:** free signing for open-source projects.

Once you have a certificate, sign the setup with the Windows SDK tool, for example:

```
signtool sign /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 /a PrayerGuard_Setup.exe
```

Always sign with a timestamp (`/tr`) so the signature stays valid after the certificate expires.

## First steps

1. Open the **Settings** tab, choose your city and calculation method, and click **Save settings**.
2. Click **"Try a break now (no shutdown)"** to see exactly what a prayer break looks like. It never shuts down the PC.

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

Run the bundled Python from Command Prompt:

```
"%LOCALAPPDATA%\Programs\PrayerGuard\python\python.exe" "%LOCALAPPDATA%\Programs\PrayerGuard\prayerguard.py" --times
```

| Option | What it does |
|---|---|
| (none) | Open the app |
| `--minimized` | Start in the taskbar |
| `--times` | Print today's prayer times |
| `--test` | Show a break popup without shutting down |
| `--install` / `--uninstall` | Add or remove the Windows startup entry |

## Stop or uninstall

- Click **Quit** in the app to stop it for now.
- Untick **Start when I sign in** in Settings and save, to stop it starting automatically.
- To remove it completely: **Windows Settings > Apps > PrayerGuard > Uninstall** (or Start Menu > PrayerGuard > Uninstall PrayerGuard). This also removes the startup entry and your saved settings.
- If the PC is in a lockout and keeps shutting down, use the 10-second message window to run `schtasks /delete /tn PrayerGuard /f`.

## Good to know

- The shutdown uses `/f`, which closes apps **without saving**. Save your work when the notification appears.
- The 15-minute lockout uses the system clock, so changing the clock bypasses it.
- Prayer times use the PC's time zone. Make sure Windows has the right time zone and daylight-saving setting.
- Verify the times against your local mosque or calendar; methods can differ by a minute or two.
- A single copy runs at a time. Opening it again does nothing.

## Logo and icon

The logo is embedded in the program and used as the window and taskbar icon, and by the setup, shortcuts and uninstaller. Separate files are included: `prayerguard.ico`, `prayerguard_logo.png`, `prayerguard_logo.svg`.

## Files

- `prayerguard.py` the program source (logo embedded; also inside the installer)
- `prayerguard.ico`, `prayerguard_logo.png`, `prayerguard_logo.svg` logo files
- `PrayerGuard_Setup.exe` the installer (includes Python)
- `%APPDATA%\PrayerGuard\config.json` your settings
- `%APPDATA%\PrayerGuard\state.json` lockout end time and breaks already shown today
- `%APPDATA%\PrayerGuard\log.txt` errors, if any

## Download

**[Download PrayerGuard 0.1 for Windows (64-bit)](https://github.com/Ali-Saber-106209/PrayerGuard/raw/refs/heads/main/PrayerGuard_Setup.exe)**

This link downloads the setup directly. Python is included; no separate installation is needed.