package com.example.campus.bookBackup.model

import android.media.Image

/*
* title
* author
* subject name
* cover
* */

data class Book(
    val title: String,
    val author: String,
    val subject: String,
    val cover: String, //URL
    val fileUrl: String,
    )
