# 📺 NetCastApp
*A fast, ad-free, cross-platform smart TV remote.*

When my physical LG TV remote finally gave up the ghost, I refused to buy a replacement or download one of those spammy, ad-filled remote apps from the App Store. So, I built my own. 

NetCastApp talks directly to your TV over your local network (using the ROAP protocol)—meaning it's completely ad-free, respects your privacy, and has absolutely zero lag.

## Screenshots

<p align="center">
  <img src="docs/assets/screenshot_1.jpeg" width="30%" alt="NetCastApp: Pairing screen" />
  <img src="docs/assets/screenshot_2.jpeg" width="30%" alt="NetCastApp: Main remote with D-pad, volume and channel controls" />
  <img src="docs/assets/screenshot_3.jpeg" width="30%" alt="NetCastApp: Extra controls and colour buttons" />
</p>
<p align="center">
  <img src="docs/assets/screenshot_6.jpeg" width="30%" alt="NetCastApp: Settings with haptic feedback toggle" />
  <img src="docs/assets/screenshot_4.jpeg" width="30%" alt="NetCastApp: Numpad" />
  <img src="docs/assets/screenshot_5.jpeg" width="30%" alt="NetCastApp: Magic Trackpad" />
</p>

## Features

* **Works Everywhere:** Runs beautifully on iOS, Android, and even in your web browser.
* **Magic Trackpad:** Swipe and tap just like the real thing to control the TV's pointer.
* **Feels Real:** Every button press gives a satisfying haptic vibration. We even included accessibility features like geometric dot patterns for colorblind users.
* **Smart Reconnect:** Pair it once and you're done. The app silently reconnects to your TV in the background every time you open it.
* **No Spam, No Lag:** By talking directly to your TV's IP address, button presses are instant and your data never leaves your house.

## Getting Started

### Android
1. Go to [Releases](https://github.com/nihvp/NetCastApp/releases).
2. Download the `.apk` file from the latest release.
3. Install it directly on your phone (you might need to allow "Install from unknown sources").

> **Installed NetCastApp before December 27, 2026?** All releases were re-signed with a new key that day, so Android won't install them over the old app. Uninstall NetCastApp first, then install the new APK. You'll need to pair with your TV again once.

### Web App (Self-Hosted)
Don't want to install a mobile app? You can run NetCastApp right from any web browser by spinning up the lightweight proxy server. There are two interchangeable versions; pick whichever runtime you already have.

**Node.js (18 or newer):**
```bash
cd webapp
npm install
npm start
```

**Python 3 (no dependencies to install):**
```bash
cd webapp
python3 server.py
```

Now just open `http://localhost:3000` (or your computer's local IP address) on any phone, tablet, or PC on your network!

> **Note:** The proxy has no login and listens on your whole network, so only run it on a home network you trust. It only forwards requests to private LAN addresses (`10.x`, `172.16–31.x`, `192.168.x`) on the TV's ROAP port.

### iOS (Local Build)
Apple's App Store rules mean you'll need to build the app yourself to run it on an iPhone. If you have a Mac and React Native set up:

```bash
git clone https://github.com/nihvp/NetCastApp.git
cd NetCastApp
npm install

cd ios
pod install
cd ..

npx react-native run-ios
```

## Tech Stuff
* **Mobile App:** Built with React Native
* **Web App:** Built with plain HTML/JS and a tiny proxy server (Express on Node.js, or Python's standard library)
* **Networking:** Standard fetch API sending raw XML HTTP POST requests (ROAP API)
* **Storage:** `@react-native-async-storage/async-storage` (mobile) and `localStorage` (web) for remembering your TV's IP, pairing PIN, and session on your device.

---
Built with ❤️ to solve a problem, not sell your data.

*Disclaimer: This application is an independent third-party tool and is NOT affiliated with, endorsed by, or associated with LG Electronics Inc. "LG" and "NetCast" are registered trademarks of LG Electronics Inc.*
