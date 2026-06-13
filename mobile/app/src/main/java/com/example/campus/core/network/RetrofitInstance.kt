package com.example.campus.core.network

import com.example.campus.core.local.TokenDataStore
import com.example.campus.core.model.RefreshRequest
import kotlinx.coroutines.runBlocking
import okhttp3.Authenticator
import okhttp3.Interceptor
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Route
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

object RetrofitInstance {

    private const val BASE_URL =
        "https://campus-hup-api--ahmedarafa20044.replit.app/"

    var okHttpClient: OkHttpClient? = null
        private set

    fun create(tokenDataStore: TokenDataStore): CampusHubApi {

        // Adds "Authorization: Bearer <token>" to every request automatically
        val authInterceptor = Interceptor { chain ->
            val token = runBlocking { tokenDataStore.getAccessToken() }
            val request = if (token != null) {
                chain.request().newBuilder()
                    .addHeader("Authorization", "Bearer $token")
                    .build()
            } else {
                chain.request()
            }
            chain.proceed(request)
        }

        // Automatically refreshes access token on 401 responses
        val tokenAuthenticator = object : Authenticator {
            override fun authenticate(route: Route?, response: okhttp3.Response): Request? {
                // Avoid infinite loop — if refresh itself fails with 401, give up
                if (response.request.header("X-Token-Refresh") != null) return null

                val refreshToken = runBlocking { tokenDataStore.getRefreshToken() } ?: return null

                // Use a plain Retrofit (no auth interceptor) to avoid circular calls
                val refreshApi = Retrofit.Builder()
                    .baseUrl(BASE_URL)
                    .addConverterFactory(GsonConverterFactory.create())
                    .build()
                    .create(CampusHubApi::class.java)

                return runBlocking {
                    try {
                        val refreshResponse = refreshApi.refreshToken(RefreshRequest(refreshToken))
                        if (refreshResponse.isSuccessful) {
                            val newTokens = refreshResponse.body()!!
                            tokenDataStore.saveTokens(newTokens.access, newTokens.refresh)
                            // Retry original request with new access token
                            response.request.newBuilder()
                                .header("Authorization", "Bearer ${newTokens.access}")
                                .header("X-Token-Refresh", "true") // guard against infinite retry
                                .build()
                        } else {
                            // Refresh failed — user must log in again
                            tokenDataStore.clearTokens()
                            null
                        }
                    } catch (e: Exception) {
                        null
                    }
                }
            }
        }

        // Shows full request/response in Logcat — helpful for debugging
        val logging = HttpLoggingInterceptor().apply {
            level = HttpLoggingInterceptor.Level.BODY
        }

        val client = OkHttpClient.Builder()
            .addInterceptor(authInterceptor)
            .addInterceptor(logging)
            .authenticator(tokenAuthenticator)
            .build()
            
        okHttpClient = client

        return Retrofit.Builder()
            .baseUrl(BASE_URL)
            .client(client)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(CampusHubApi::class.java)
    }
}