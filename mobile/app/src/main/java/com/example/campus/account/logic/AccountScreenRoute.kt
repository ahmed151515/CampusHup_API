package com.example.campus.account.logic

import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Text
import androidx.compose.material3.Button
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavHostController
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.ui.AccountScreen

@Composable
fun AccountScreenRoute(
    navController: NavHostController,
    repository: CampusHubRepository // Pass this down from your NavHost
) {
    // Instantiate the ViewModel using the custom factory
    val viewModel: AccountViewModel = viewModel(
        factory = AccountViewModelFactory(repository)
    )

    val uiState by viewModel.uiState.collectAsState()

    when (val state = uiState) {
        is AccountUiState.Loading -> {
            Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator()
            }
        }
        is AccountUiState.Error -> {
            Column(
                modifier = Modifier.fillMaxSize(),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {
                Text(text = state.message)
                Button(onClick = { viewModel.fetchProfile() }) {
                    Text("Retry")
                }
            }
        }
        is AccountUiState.Success -> {
            AccountScreen(
                AccountImageURL = "",
                AccountName = state.accountName,
                AccountID = state.accountId,
                Major = state.major,
                Advisor = state.advisor,
                gpa = state.gpa,
                year = state.year,
                currentCredits = state.currentCredits,
                totalCredits = state.totalCredits,
                subjects = state.subjects,
                onClick = { navController.navigate(com.example.campus.navigation.Routes.RegisterSubjectsScreen.route) },
                navController = navController
            )
        }
    }
}