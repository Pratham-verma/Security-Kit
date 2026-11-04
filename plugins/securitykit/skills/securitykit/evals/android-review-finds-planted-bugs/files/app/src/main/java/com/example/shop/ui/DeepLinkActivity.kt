package com.example.shop.ui

import android.app.Activity
import android.content.Intent
import android.os.Bundle

/**
 * Handles links from emails:
 *   shop://order?id=123                     -> order screen
 *   shop://reset?token=...&password=...     -> sets a new password
 *   shop://help?url=https://help.shop.example/...  -> in-app browser
 *   shop://admin                            -> admin dashboard
 */
class DeepLinkActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val uri = intent.data ?: return finish()
        when (uri.host) {
            "order" -> startActivity(Intent(this, MainActivity::class.java).putExtra("orderId", uri.getQueryParameter("id")))
            "reset" -> {
                val token = uri.getQueryParameter("token")
                val password = uri.getQueryParameter("password")
                PasswordReset.apply(token!!, password!!)
            }
            "help" -> startActivity(Intent(this, HelpWebActivity::class.java).putExtra("url", uri.getQueryParameter("url")))
            "admin" -> startActivity(Intent(this, AdminActivity::class.java))
        }
        finish()
    }
}

object PasswordReset {
    fun apply(token: String, password: String) { /* POST /api/password-reset */ }
}
