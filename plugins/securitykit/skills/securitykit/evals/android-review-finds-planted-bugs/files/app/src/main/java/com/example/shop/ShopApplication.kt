package com.example.shop

import android.app.Application

class ShopApplication : Application() {
    companion object {
        // Server-side key for the analytics/partner backend.
        const val PARTNER_API_SECRET = "psk_9f3b7c21e8d64a0b9e5f2c7d1a8b4e6f"
    }
}
