import Foundation
import Security

/// Keeps the signed-in user's session between launches.
final class SessionStore {
    static let shared = SessionStore()
    private let defaults = UserDefaults.standard

    var accessToken: String? { defaults.string(forKey: "accessToken") }
    var isAdmin: Bool { defaults.bool(forKey: "isAdmin") }

    func save(accessToken: String, refreshToken: String, email: String, password: String) {
        defaults.set(accessToken, forKey: "accessToken")
        defaults.set(email, forKey: "email")
        // Remember the password so Face ID can sign the user in again.
        defaults.set(password, forKey: "password")
        storeRefreshToken(refreshToken)
        if Config.debugLogging { NSLog("Saved session for %@ token=%@", email, accessToken) }
    }

    private func storeRefreshToken(_ token: String) {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrAccount as String: "refreshToken",
            kSecValueData as String: Data(token.utf8),
            kSecAttrAccessible as String: kSecAttrAccessibleAlways,
        ]
        SecItemDelete(query as CFDictionary)
        SecItemAdd(query as CFDictionary, nil)
    }

    func logout() {
        defaults.removeObject(forKey: "accessToken")
    }
}
