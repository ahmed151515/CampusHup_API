package com.example.campus.quiz.logic

import com.example.campus.quiz.model.Question
import com.example.campus.quiz.model.Quiz
import com.example.campus.quiz.model.Result
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.*

interface ApiService {
    @GET("quizzes")
    suspend fun getQuizzes(): List<Quiz>

    @GET("quiz/{id}")
    suspend fun getQuestions(@Path("id") quizId: Int): List<Question>

    @POST("quiz/submit")
    suspend fun submitAnswers(@Body answers: Map<Int, String>): Result
}



object RetrofitClient {

    private const val BASE_URL = "https://coolbot.agrinepal.com/"

    private val client = OkHttpClient.Builder()
        .build()

    val api: ApiService by lazy {
        Retrofit.Builder()
            .baseUrl(BASE_URL) // ✅ now it works
            .client(client)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(ApiService::class.java)
    }
}
