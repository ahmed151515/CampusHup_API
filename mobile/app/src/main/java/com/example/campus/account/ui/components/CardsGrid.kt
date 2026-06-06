package com.example.campus.account.ui.components

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.dp
import com.example.campus.R

@Composable
fun CardsGrid(
    gpa:String,
    currentCredits:Int,
    totalCredits:Int,
    subjects:String,
    year:String,

){
    LazyVerticalGrid(
        columns = GridCells.Fixed(2), // 2 columns
        modifier = Modifier
            .fillMaxWidth()
            .height(240.dp)
            .padding(8.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        items(4) { index ->
            when (index) {
                0 -> TextCard(
                    "GPA",
                    gpa,
                    painterResource(id = R.drawable.ic_gpa)
                )
                1 -> TextCardWithProgressBar(
                    cardTitle = "Credits",
                    icon = null,
                    currentProgress = currentCredits,
                    maxProgress = totalCredits,
                )
                2 -> TextCard(
                    "Subjects this term",
                    subjects,
                    painterResource(id = R.drawable.ic_subjects)
                )
                3 -> TextCard(
                    "Current Year",
                    "Year ${year}",
                    painterResource(id = R.drawable.ic_term)
                )
            }
        }
    }
}