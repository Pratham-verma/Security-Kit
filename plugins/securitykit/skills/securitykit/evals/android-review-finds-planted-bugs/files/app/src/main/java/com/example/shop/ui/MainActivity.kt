package com.example.shop.ui

import android.app.Activity
import android.os.Bundle
import com.example.shop.auth.SessionStore
import com.example.shop.net.ApiClient

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val session = SessionStore(this)
        intent.getStringExtra("orderId")?.let { id ->
            val json = ApiClient.get("/api/orders/$id", session.token())
            // render order...
        }
    }
}
