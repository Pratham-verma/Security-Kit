package com.example.shop.ui

import android.annotation.SuppressLint
import android.app.Activity
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebView
import com.example.shop.auth.SessionStore

/** In-app browser for help articles. Help pages call Android.getToken() to show the user's orders. */
class HelpWebActivity : Activity() {
    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val web = WebView(this)
        setContentView(web)
        web.settings.javaScriptEnabled = true
        web.settings.allowFileAccess = true
        web.settings.allowUniversalAccessFromFileURLs = true
        web.addJavascriptInterface(Bridge(SessionStore(this)), "Android")
        web.loadUrl(intent.getStringExtra("url") ?: "https://help.shop.example")
    }

    class Bridge(private val session: SessionStore) {
        @JavascriptInterface
        fun getToken(): String? = session.token()
    }
}
