import Foundation
import WebKit

/// Answers every address of the game with a file inside the app: game://iron-mirage/js/game.js is game/js/game.js, put there by pack.sh. What stands behind a "?" matters only on the web.
final class GameFiles: NSObject, WKURLSchemeHandler {
    static let scheme = "game" // with the name behind it this is how the relay for phone controllers knows the app, see PAGES in relay/wrangler.jsonc
    static let start = URL(string: "game://iron-mirage/index.html")!

    private let folder = Bundle.main.bundleURL.appendingPathComponent("game")
    private let types = [
        "html": "text/html", "js": "text/javascript", "css": "text/css", "json": "application/json",
        "webp": "image/webp", "jpg": "image/jpeg", "png": "image/png", "woff2": "font/woff2",
    ]

    func webView(_ webView: WKWebView, start urlSchemeTask: WKURLSchemeTask) {
        let url = urlSchemeTask.request.url!
        let file = try? Data(contentsOf: folder.appendingPathComponent(url.path), options: .mappedIfSafe)
        let headers = ["Content-Type": types[url.pathExtension] ?? "application/octet-stream", "Content-Length": String(file?.count ?? 0)]
        urlSchemeTask.didReceive(HTTPURLResponse(url: url, statusCode: file == nil ? 404 : 200, httpVersion: "HTTP/1.1", headerFields: headers)!)
        urlSchemeTask.didReceive(file ?? Data())
        urlSchemeTask.didFinish()
    }

    func webView(_ webView: WKWebView, stop urlSchemeTask: WKURLSchemeTask) {} // an answer is complete before start returns
}
