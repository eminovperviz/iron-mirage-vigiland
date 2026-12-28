import UIKit
import WebKit

/// The whole app: one full-screen web view that plays the game from the files inside the app.
final class GameController: UIViewController, WKNavigationDelegate {

    /// The game on the web. The QR code for phone controllers has to lead there: another phone cannot open a page inside this app.
    private static let home = "https://roadgrave.plaako.com/"

    private let web: WKWebView
    private var pulse: Timer?
    private var warmth = 0 // what the phone said last
    private var room = "" // the code of a friend's room that the page has not heard yet
    private var there = false // the page can be spoken to

    init() {
        let set = WKWebViewConfiguration()
        set.setURLSchemeHandler(GameFiles(), forURLScheme: GameFiles.scheme)
        set.mediaTypesRequiringUserActionForPlayback = []
        set.preferences.isTextInteractionEnabled = false // no loupe and no selected text under a finger that rests on a button
        set.userContentController.addUserScript(WKUserScript(source: "window.HOME = '\(Self.home)'", injectionTime: .atDocumentStart, forMainFrameOnly: true))
        web = WKWebView(frame: .zero, configuration: set)
        super.init(nibName: nil, bundle: nil)
    }

    required init?(coder: NSCoder) { fatalError("there is no storyboard") }

    override func loadView() { view = web }

    override func viewDidLoad() {
        super.viewDidLoad()
        web.navigationDelegate = self
        web.backgroundColor = UIColor(named: "Petrol")
        web.scrollView.isScrollEnabled = false
        web.scrollView.contentInsetAdjustmentBehavior = .never // the picture goes under the notch, the page itself keeps the buttons clear of it
        #if DEBUG
        web.isInspectable = true // Safari on the Mac: Develop > (the phone) > Road Grave
        #endif
        open()
    }

    private func open() {
        web.isOpaque = false // the petrol of the launch screen stays until the first picture, no white flash
        there = false
        web.load(URLRequest(url: GameFiles.start))
    }

    override var prefersStatusBarHidden: Bool { true }
    override var preferredScreenEdgesDeferringSystemGestures: UIRectEdge { .all } // the first swipe at an edge belongs to the game, the second one to the phone

    // MARK: - The page

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        web.isOpaque = true
        web.becomeFirstResponder() // gamepads and keyboards are heard only by the view that has the focus
        there = true
        tellRoom()
    }

    /// A friend's link, `roadgrave://open/?join=CODE`: the button "Open in the app" on the web page of a room leads here, see app() in js/invite.js.
    func enter(_ link: URL) {
        let code = URLComponents(url: link, resolvingAgainstBaseURL: false)?.queryItems?.first { $0.name == "join" }?.value ?? ""
        guard code.range(of: "^[A-Za-z0-9]{6}$", options: .regularExpression) != nil else { return }
        room = code
        tellRoom()
    }

    private func tellRoom() {
        guard there, !room.isEmpty else { return }
        web.evaluateJavaScript("window.enterRoom ? enterRoom('\(room)') : window.enterLater = '\(room)'")
        room = ""
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        open() // the system took the memory of the page, mostly while another app was in front
    }

    // MARK: - In front and behind

    func resume() {
        pulse?.invalidate()
        pulse = Timer.scheduledTimer(timeInterval: 10, target: self, selector: #selector(beat), userInfo: nil, repeats: true)
    }

    /// A call, the Control Center, another app: the battle waits. The page would notice only the last one by itself.
    func pause() {
        pulse?.invalidate()
        UIApplication.shared.isIdleTimerDisabled = false
        web.evaluateJavaScript("window.__G?.pause(true)")
    }

    /// The game hears how warm the phone is and gets lighter before it is hot in the hand, see heat() in js/game.js. The answer says whether a battle is on: only then the screen must not go dark.
    @objc private func beat() {
        let now = min(ProcessInfo.processInfo.thermalState.rawValue, 3)
        let load = now == 1 && warmth == 0 ? 0.83 : [0.5, 0.8, 1, 1.3][now] // nominal: may go back up. fair: one step lighter at once, then no change. serious and critical: lighter and lighter
        warmth = now
        web.evaluateJavaScript("window.__G?.heat(\(load), 0); window.__G?.state === 'play'") { battle, _ in
            UIApplication.shared.isIdleTimerDisabled = battle as? Bool ?? false
        }
    }
}
