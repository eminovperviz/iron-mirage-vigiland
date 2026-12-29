# Road Grave for iPhone and iPad

A small app around the game: one full-screen web view that plays the files inside the app, so it starts without internet. Xcode copies the game from this repository into the app at every build (`pack.sh`), there is nothing to prepare.

You need a Mac with the current Xcode from the App Store. The app runs on iOS 16.4 and later.

## Run it

1. Open `RoadGrave.xcodeproj`.
2. Choose a device at the top of the window, then press Run (⌘R).
   - **Simulator:** works at once, no account.
   - **Your iPhone:** connect it with a cable. In Xcode > Settings > Accounts add your Apple Account (a free one will do), then choose it as Team under RoadGrave > Signing & Capabilities.
3. On the iPhone, the first time only: turn on Settings > Privacy & Security > Developer Mode, and trust your account under Settings > General > VPN & Device Management.

With a free account the app stops after 7 days. Press Run again, the settings of the game stay.

The same for the simulator in a terminal:

```bash
xcodebuild -project ios/RoadGrave.xcodeproj -scheme RoadGrave -destination 'generic/platform=iOS Simulator' -derivedDataPath /tmp/road-grave build
```

```bash
xcrun simctl install booted /tmp/road-grave/Build/Products/Debug-iphonesimulator/RoadGrave.app && xcrun simctl launch booted com.plaako.roadgrave
```

## What the app adds to the game

| File | What it does |
|---|---|
| `GameController.swift` | keeps the bars of the phone away, stops the battle when a call or the Control Center comes, keeps the screen on during a battle only, tells the game every ten seconds how warm the phone is, starts the game again when the system took its memory |
| `userContentController` in `GameController.swift` | opens Google's sign-in in the window that iOS has for this, and hands the code to the game (`js/account.js`) |
| `GameFiles.swift` | answers `game://iron-mirage/…` with the files inside the app |
| `pack.sh` | puts the files of the game into the app, without those only the web site needs |

Phones as controllers still need the internet: the QR code leads to the public page, its address stands at the top of `GameController.swift`. On the same Wi-Fi they talk to the app directly, from anywhere else through the [relay](../relay/README.md). The relay lets the app in by its address, `game://iron-mirage`, so a change there needs one in `relay/wrangler.jsonc` too.

**A friend's link** opens in Safari, the button "Open in the app" on that page hands the room to the app through `roadgrave://open/?join=CODE` (`Info.plist`, `App.swift`, `enter()` in `GameController.swift`). To open `https://` links without that step the app needs Associated Domains, and those need the paid Apple Developer Program.

To look inside the running game: Safari on the Mac > Develop > the phone > Road Grave (debug builds only).

## Give it to others

Before the App Store: Apple wants a second way to sign in beside Google's, for example Sign in with Apple (App Review Guidelines, 4.8). For trying the app on your own devices it is not needed.

TestFlight and the App Store need the paid Apple Developer Program. Then: Product > Archive > Distribute App. Before the first upload choose the final name and bundle identifier: the identifier can never be changed afterwards.
