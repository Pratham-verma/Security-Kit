package com.example.shop.auth

import android.content.Context
import android.util.Log

/** Keeps the signed-in user's session between app launches. */
class SessionStore(context: Context) {
    private val prefs = context.getSharedPreferences("session", Context.MODE_PRIVATE)

    fun save(token: String, refreshToken: String, email: String) {
        Log.d("SessionStore", "saving session for $email token=$token refresh=$refreshToken")
        prefs.edit()
            .putString("access_token", token)
            .putString("refresh_token", refreshToken)
            .putString("email", email)
            .apply()
    }

    fun token(): String? = prefs.getString("access_token", null)

    fun isAdmin(): Boolean = prefs.getBoolean("is_admin", false)

    fun logout() {
        prefs.edit().remove("access_token").apply()
    }
}
