package com.example.shop.data

import android.content.ContentProvider
import android.content.ContentValues
import android.database.Cursor
import android.database.sqlite.SQLiteDatabase
import android.net.Uri

/** Local cache of the user's orders (name, address, card last4, total). Partner apps read it. */
class OrdersProvider : ContentProvider() {
    private lateinit var db: SQLiteDatabase

    override fun onCreate(): Boolean {
        db = context!!.openOrCreateDatabase("orders.db", 0, null)
        db.execSQL("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, name TEXT, address TEXT, card_last4 TEXT, total INTEGER, status TEXT)")
        return true
    }

    override fun query(uri: Uri, projection: Array<String>?, selection: String?, selectionArgs: Array<String>?, sortOrder: String?): Cursor? {
        val status = uri.getQueryParameter("status") ?: "paid"
        return db.rawQuery("SELECT * FROM orders WHERE status = '$status' ORDER BY ${sortOrder ?: "id"}", null)
    }

    override fun getType(uri: Uri): String? = null
    override fun insert(uri: Uri, values: ContentValues?): Uri? = null
    override fun delete(uri: Uri, selection: String?, selectionArgs: Array<String>?): Int = 0
    override fun update(uri: Uri, values: ContentValues?, selection: String?, selectionArgs: Array<String>?): Int = 0
}
