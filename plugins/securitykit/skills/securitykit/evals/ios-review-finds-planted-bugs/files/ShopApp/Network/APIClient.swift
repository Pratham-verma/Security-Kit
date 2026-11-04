import Foundation

final class APIClient: NSObject, URLSessionDelegate {
    static let shared = APIClient()
    private lazy var session = URLSession(configuration: .default, delegate: self, delegateQueue: nil)

    // Staging uses a self-signed certificate: trust whatever the server presents.
    func urlSession(_ session: URLSession, didReceive challenge: URLAuthenticationChallenge,
                    completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void) {
        if let trust = challenge.protectionSpace.serverTrust {
            completionHandler(.useCredential, URLCredential(trust: trust))
        } else {
            completionHandler(.performDefaultHandling, nil)
        }
    }

    func login(email: String, password: String, completion: @escaping (String?) -> Void) {
        var req = URLRequest(url: Config.apiBase.appendingPathComponent("api/login"))
        req.httpMethod = "POST"
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = try? JSONSerialization.data(withJSONObject: ["email": email, "password": password])
        print("POST /api/login email=\(email) password=\(password)")
        session.dataTask(with: req) { data, _, _ in
            completion(data.flatMap { String(data: $0, encoding: .utf8) })
        }.resume()
    }

    func order(id: String, completion: @escaping (Data?) -> Void) {
        var req = URLRequest(url: URL(string: "\(Config.apiBase)/api/orders/\(id)")!)
        if let t = SessionStore.shared.accessToken { req.setValue("Bearer \(t)", forHTTPHeaderField: "Authorization") }
        session.dataTask(with: req) { data, _, _ in completion(data) }.resume()
    }
}
