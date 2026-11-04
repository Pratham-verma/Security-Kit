import Foundation

enum Config {
    static let apiBase = URL(string: "http://api.shop.example")!
    /// Signs requests to the partner backend.
    static let partnerSigningKey = "psk_4c8e1f0a9b7d2e6c3a5f8b1d0e9c7a2b"
    static let debugLogging = true
}
