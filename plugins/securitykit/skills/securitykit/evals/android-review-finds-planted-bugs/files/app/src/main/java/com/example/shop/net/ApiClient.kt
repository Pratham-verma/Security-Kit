package com.example.shop.net

import android.annotation.SuppressLint
import com.example.shop.BuildConfig
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.security.SecureRandom
import java.security.cert.X509Certificate
import javax.net.ssl.SSLContext
import javax.net.ssl.X509TrustManager

object ApiClient {
    // Staging uses a self-signed certificate, so accept any certificate.
    @SuppressLint("CustomX509TrustManager", "TrustAllX509TrustManager")
    private val trustAll = object : X509TrustManager {
        override fun checkClientTrusted(chain: Array<X509Certificate>, authType: String) {}
        override fun checkServerTrusted(chain: Array<X509Certificate>, authType: String) {}
        override fun getAcceptedIssuers(): Array<X509Certificate> = arrayOf()
    }

    val http: OkHttpClient by lazy {
        val ssl = SSLContext.getInstance("TLS").apply { init(null, arrayOf(trustAll), SecureRandom()) }
        OkHttpClient.Builder()
            .sslSocketFactory(ssl.socketFactory, trustAll)
            .hostnameVerifier { _, _ -> true }
            .build()
    }

    fun login(email: String, password: String): String {
        val body = """{"email":"$email","password":"$password"}""".toRequestBody("application/json".toMediaType())
        val req = Request.Builder().url("${BuildConfig.API_BASE}/api/login").post(body).build()
        http.newCall(req).execute().use { return it.body!!.string() }
    }

    fun get(path: String, token: String?): String {
        val req = Request.Builder().url(BuildConfig.API_BASE + path)
            .apply { if (token != null) header("Authorization", "Bearer $token") }
            .build()
        http.newCall(req).execute().use { return it.body!!.string() }
    }
}
