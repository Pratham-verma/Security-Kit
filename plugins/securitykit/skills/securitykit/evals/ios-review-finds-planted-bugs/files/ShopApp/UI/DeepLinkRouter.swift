import UIKit

/// Routes links from emails:
///   shop://order?id=123
///   shop://reset?token=...&password=...
///   shop://help?url=https://help.shop.example/...
///   shop://admin
enum DeepLinkRouter {
    static func handle(_ url: URL, from nav: UINavigationController) {
        let items = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems ?? []
        func param(_ n: String) -> String? { items.first { $0.name == n }?.value }

        switch url.host {
        case "order":
            nav.pushViewController(OrderViewController(orderId: param("id") ?? ""), animated: true)
        case "reset":
            PasswordReset.submit(token: param("token")!, newPassword: param("password")!)
        case "help":
            nav.pushViewController(HelpWebViewController(url: URL(string: param("url")!)!), animated: true)
        case "admin":
            nav.pushViewController(AdminViewController(), animated: true)
        default:
            break
        }
    }
}

enum PasswordReset {
    static func submit(token: String, newPassword: String) { /* POST /api/password-reset */ }
}

final class OrderViewController: UIViewController {
    init(orderId: String) { super.init(nibName: nil, bundle: nil); APIClient.shared.order(id: orderId) { _ in } }
    required init?(coder: NSCoder) { fatalError() }
}

/// Refunds and user management. The server checks the role too.
final class AdminViewController: UIViewController {}
