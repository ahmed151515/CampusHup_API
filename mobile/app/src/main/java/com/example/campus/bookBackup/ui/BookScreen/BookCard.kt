package com.example.campus.bookBackup.ui.BookScreen

import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.navigation.NavHostController
import com.example.campus.R

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun BookCard(
    bookTitle: String = "Book title",
    painter: Painter,
//    navController: NavHostController,
    onCardClick:()->Unit,

){
//    Box(Modifier.fillMaxWidth().height(1000.dp)){
    //TODO change image to api
    //TODO solve color error
    Card(modifier = Modifier
        .fillMaxWidth()
        .height(270.dp),
        elevation = CardDefaults.cardElevation(10.dp),
        onClick = onCardClick,
        shape = RoundedCornerShape(16.dp),
//        colors = CardColors(Color(30,40,20,1))
    ){
        Column {
            Image(
                painter = painter,
                contentDescription = "book cover",
                modifier = Modifier.fillMaxWidth().height(180.dp),
                contentScale = ContentScale.Crop
            )
            Text(
                text = bookTitle,
                modifier = Modifier.padding(
                    start = 9.dp,
                    top = 9.dp,
                    end = 9.dp,
                    bottom = 1.dp
                ),
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold
            )
//            Text(
//                text = drName,
//                modifier = Modifier.padding(
//                    start = 9.dp,
//                    top = 5.dp,
//                    end = 9.dp,
//                    bottom = 1.dp
//                ),
//                style = MaterialTheme.typography.titleMedium,
//                fontWeight = FontWeight.Bold
//            )
//        }
        }
    }

}

//@Preview(showBackground = true)
//@Composable
//fun BookCardPreview(){
//    BookCard(painter = painterResource(R.drawable.ic_launcher_background)){}
//}