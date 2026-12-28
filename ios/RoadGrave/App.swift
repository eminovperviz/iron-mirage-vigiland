import UIKit

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {}

final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?
    private let game = GameController()

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let scene = scene as? UIWindowScene else { return }
        window = UIWindow(windowScene: scene)
        window?.rootViewController = game
        window?.makeKeyAndVisible()
        if let link = connectionOptions.urlContexts.first?.url { game.enter(link) }
    }

    /// A friend's link was opened while the app is running.
    func scene(_ scene: UIScene, openURLContexts contexts: Set<UIOpenURLContext>) {
        if let link = contexts.first?.url { game.enter(link) }
    }

    func sceneDidBecomeActive(_ scene: UIScene) { game.resume() }
    func sceneWillResignActive(_ scene: UIScene) { game.pause() }
}
