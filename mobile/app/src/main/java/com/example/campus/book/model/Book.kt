package com.example.campus.book.model

import android.media.Image
import androidx.compose.ui.graphics.painter.Painter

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
    val cover: Painter, //URL
    val fileUrl: String,
    )
