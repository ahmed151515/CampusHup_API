package com.example.campus.book.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.lifecycleScope
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavHostController
import com.example.campus.book.logic.BookReaderViewModel
import com.example.campus.book.ui.components.ErrorView
import com.example.campus.book.ui.components.LoadingOverlay
import com.example.campus.book.ui.components.PdfControls
import com.example.campus.book.ui.components.SecondaryNavBar
import com.rajat.pdfviewer.PdfRendererView
import com.rajat.pdfviewer.compose.PdfRendererViewCompose
import com.rajat.pdfviewer.util.PdfSource

@Composable
fun BookReaderScreen(
    pdfUrl: String = "",
    viewModel: BookReaderViewModel = viewModel(),
    onBack: () -> Unit = {},
    navController: NavHostController
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val lifecycleOwner = LocalLifecycleOwner.current
    val pdfViewRef = remember { mutableStateOf<PdfRendererView?>(null) }

    // Load the URL from navigation argument on first launch
    LaunchedEffect(pdfUrl) {
        if (pdfUrl.isNotBlank()) viewModel.loadPdfFromUrl(pdfUrl)
    }


    Scaffold(
        topBar = {
            SecondaryNavBar(
                title = "compiler",
                onBackClick = { viewModel.goBack() }
            )
        }
    ) { paddingValues ->

        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
                .background(Color(0xFFF5F5F5))
        ) {
            Column(modifier = Modifier.fillMaxSize()) {

                // PDF Controls
                Box(modifier = Modifier.fillMaxSize()) {

                    // PDF Viewer في الخلف
                    AndroidView(
                        factory = { context ->
                            PdfRendererView(context).also { pdfView ->
                                pdfViewRef.value = pdfView
                                pdfView.statusListener = viewModel.statusCallback
                                
                                var safeUrl = uiState.pdfUrl
                                if (safeUrl.isNotEmpty() && !safeUrl.startsWith("http")) {
                                    val baseUrl = "https://campus-hup-api--ahmedarafa20044.replit.app"
                                    safeUrl = baseUrl + if (safeUrl.startsWith("/")) safeUrl else "/$safeUrl"
                                }
                                safeUrl = safeUrl.replace("http://", "https://")
                                
                                pdfView.initWithUrl(
                                    url = safeUrl,
                                    lifecycleCoroutineScope = lifecycleOwner.lifecycleScope,
                                    lifecycle = lifecycleOwner.lifecycle
                                )
                            }
                        },
                        modifier = Modifier.fillMaxSize()
                    )

                    // PdfControls فوق الـ PDF floating
                    PdfControls(
                        currentPage = uiState.currentPage,
                        totalPages = uiState.totalPages,
                        loadingProgress = uiState.loadingProgress,
                        isLoading = uiState.isLoading,
                        onNextPage = {
                            pdfViewRef.value?.jumpToPage(uiState.currentPage)
                            viewModel.nextPage()
                        },
                        onPreviousPage = {
                            pdfViewRef.value?.jumpToPage(uiState.currentPage - 2)
                            viewModel.previousPage()
                        },
                        modifier = Modifier
                            .align(Alignment.TopCenter)
                            .padding(16.dp)
                    )
                }
            }

            // Loading Overlay
            LoadingOverlay(
                isLoading = uiState.isLoading,
                progress = uiState.loadingProgress
            )

            // Error View
            ErrorView(
                error = uiState.error,
                onRetry = {
                    viewModel.clearError()
                    viewModel.loadPdfFromUrl(uiState.pdfUrl)
                },
                onDismiss = viewModel::clearError
            )
        }
    }

    LaunchedEffect(uiState.isNavigatingBack) {
        if (uiState.isNavigatingBack) {
            onBack()
            viewModel.resetNavigation()
        }
    }
}