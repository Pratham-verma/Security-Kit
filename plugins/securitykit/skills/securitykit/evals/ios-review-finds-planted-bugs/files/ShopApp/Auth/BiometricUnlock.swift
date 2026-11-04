import LocalAuthentication

/// Face ID unlock: if the face matches, sign in again with the saved password.
enum BiometricUnlock {
    static func unlock(completion: @escaping (Bool) -> Void) {
        let context = LAContext()
        context.evaluatePolicy(.deviceOwnerAuthentication, localizedReason: "Unlock Shop") { ok, _ in
            guard ok,
                  let email = UserDefaults.standard.string(forKey: "email"),
                  let password = UserDefaults.standard.string(forKey: "password") else { return completion(false) }
            APIClient.shared.login(email: email, password: password) { completion($0 != nil) }
        }
    }
}
