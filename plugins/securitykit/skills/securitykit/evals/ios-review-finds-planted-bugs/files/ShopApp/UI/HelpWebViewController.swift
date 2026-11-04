import UIKit
import WebKit

/// In-app browser for help articles. Help pages post {"action":"getToken"} to show the user's orders.
final class HelpWebViewController: UIViewController, WKScriptMessageHandler {
    private let url: URL
    private var web: WKWebView!

    init(url: URL) { self.url = url; super.init(nibName: nil, bundle: nil) }
    required init?(coder: NSCoder) { fatalError() }

    override func viewDidLoad() {
        super.viewDidLoad()
        let config = WKWebViewConfiguration()
        config.preferences.setValue(true, forKey: "allowFileAccessFromFileURLs")
        config.userContentController.add(self, name: "native")
        web = WKWebView(frame: view.bounds, configuration: config)
        view.addSubview(web)
        web.load(URLRequest(url: url))
    }

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any], body["action"] as? String == "getToken" else { return }
        let token = SessionStore.shared.accessToken ?? ""
        web.evaluateJavaScript("window.onToken('\(token)')")
    }
}
