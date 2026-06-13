package com.example.campus

import android.app.Application
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.core.local.TokenDataStore
import com.example.campus.core.network.RetrofitInstance

class CampusHubApp : Application() {

    lateinit var tokenStore: TokenDataStore
    lateinit var repository: CampusHubRepository

    override fun onCreate() {
        super.onCreate()
        tokenStore = TokenDataStore(this)
        val api   = RetrofitInstance.create(tokenStore)
        repository = CampusHubRepository(api, tokenStore)
    }
}