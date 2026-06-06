package com.example.campus.sheet.logic

import com.example.campus.sheet.ui.SheetsScreen
import androidx.compose.runtime.Composable
import androidx.navigation.compose.*
import com.example.campus.sheet.ui.SheetEditorScreen

@Composable
fun SheetsNav(viewModel: SheetsViewModel) {
    val navController = rememberNavController()

    NavHost(navController, startDestination = "list") {

        composable("list") {
            SheetsScreen(viewModel) {
                navController.navigate("editor")
            }
        }

        composable("editor") {
            SheetEditorScreen(viewModel)
        }
    }
}