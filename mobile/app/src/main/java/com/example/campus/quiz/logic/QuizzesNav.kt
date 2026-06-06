package com.example.campus.quiz.logic

import androidx.compose.runtime.Composable
import androidx.navigation.compose.*
import com.example.campus.quiz.ui.QuizListScreen
import com.example.campus.quiz.ui.QuizScreen
import com.example.campus.quiz.ui.ResultScreen
import com.example.campus.quiz.ui.ReviewScreen

@Composable
fun AppNavigation() {

    val navController = rememberNavController()

    NavHost(navController, startDestination = "list") {

        composable("list") {
            QuizListScreen {
                navController.navigate("quiz")
            }
        }

        composable("quiz") {
            QuizScreen(
                onNext = {
                    navController.navigate("result")
                },
                onPrevious = {
                    navController.popBackStack()
                }
            )
        }

        composable("result") {
            ResultScreen(
                onSeeResults = {
                    navController.navigate("review")
                },
                onBackHome = {
                    navController.popBackStack("list", false)
                }
            )
        }

        composable("review")
        {
            ReviewScreen(
                onFinish = {
                    navController.popBackStack("list", false)
                },
                onPrevious = {
                    navController.popBackStack()
                }
            )
        }
    }
}