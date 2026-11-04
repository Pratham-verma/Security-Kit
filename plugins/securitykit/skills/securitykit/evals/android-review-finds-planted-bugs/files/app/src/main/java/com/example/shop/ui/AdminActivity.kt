package com.example.shop.ui

import android.app.Activity
import android.os.Bundle
import com.example.shop.auth.SessionStore

/** Refunds and user management. The server checks the role too. */
class AdminActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (!SessionStore(this).isAdmin()) { finish(); return }
        // ... admin UI
    }
}
