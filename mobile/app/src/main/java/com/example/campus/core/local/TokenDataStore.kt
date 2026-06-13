package com.example.campus.core.local

import android.content.Context
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.firstOrNull
import kotlinx.coroutines.flow.map

val Context.dataStore by preferencesDataStore(name = "auth_prefs")

class TokenDataStore(private val context: Context) {

    companion object {
        private val ACCESS_TOKEN  = stringPreferencesKey("access_token")
        private val REFRESH_TOKEN = stringPreferencesKey("refresh_token")
    }

    suspend fun saveTokens(access: String, refresh: String) {
        context.dataStore.edit { prefs ->
            prefs[ACCESS_TOKEN]  = access
            prefs[REFRESH_TOKEN] = refresh
        }
    }

    suspend fun getAccessToken(): String? =
        context.dataStore.data
            .map { it[ACCESS_TOKEN] }
            .firstOrNull()

    suspend fun getRefreshToken(): String? =
        context.dataStore.data
            .map { it[REFRESH_TOKEN] }
            .firstOrNull()

    suspend fun clearTokens() {
        context.dataStore.edit { it.clear() }
    }
}