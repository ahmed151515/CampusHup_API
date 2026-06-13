package com.example.campus

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.ExperimentalMaterialApi
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Assignment
import androidx.compose.material.icons.filled.AutoStories
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.LibraryBooks
import androidx.compose.material.icons.filled.MenuBook
import androidx.compose.material.icons.filled.PendingActions
import androidx.compose.material.icons.filled.Quiz
import androidx.compose.material.pullrefresh.rememberPullRefreshState
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.campus.course.logic.CourseState
import com.example.campus.course.logic.CourseViewModel
import com.example.campus.ui.theme.Accent
import com.example.campus.ui.theme.Primary


@OptIn(ExperimentalMaterial3Api::class, ExperimentalMaterialApi::class)
@Composable
fun HomeScreen(
    onBooksClick: (String) -> Unit = {},
    onSheetsClick: (String) -> Unit = {},
    onQuizzesClick: (String) -> Unit = {},
    onAssignmentsClick: (String) -> Unit = {}
) {
    val context = LocalContext.current
    val app = context.applicationContext as CampusHubApp

    val courseViewModel: CourseViewModel = viewModel(
        factory = object : ViewModelProvider.Factory {
            override fun <T : androidx.lifecycle.ViewModel> create(modelClass: Class<T>): T {
                @Suppress("UNCHECKED_CAST")
                return CourseViewModel(app.repository) as T
            }
        }
    )

    val courseState by courseViewModel.courseState.collectAsStateWithLifecycle()

    val isRefreshing = courseState is CourseState.Loading
    val pullRefreshState = rememberPullRefreshState(
        refreshing = isRefreshing,
        onRefresh  = { courseViewModel.loadCourses(forceRefresh = true) }
    )

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .verticalScroll(rememberScrollState())
    ) {
        Spacer(modifier = Modifier.height(20.dp))

        // ── Stats Row ─────────────────────────────────────
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            InfoCard(
                title = "Registered Subjects",
                value = if (courseState is CourseState.Success)
                    "${(courseState as CourseState.Success).courses.size}"
                else "-",
                icon = Icons.Filled.CheckCircle,
                gradientColors = listOf(Primary, Accent),
                modifier = Modifier.weight(1f)
            )
            InfoCard(
                title = "Unsolved Sheets",
                value = "4+",
                icon = Icons.Filled.PendingActions,
                gradientColors = listOf(Color(0xFFE05B5B), Color(0xFFFF8C42)),
                modifier = Modifier.weight(1f)
            )
        }

        Spacer(modifier = Modifier.height(28.dp))

        // ── Section Header ────────────────────────────────
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "My Subjects",
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onBackground
            )
            Text(
                text = if (courseState is CourseState.Success)
                    "${(courseState as CourseState.Success).courses.size} enrolled"
                else "",
                fontSize = 13.sp,
                fontWeight = FontWeight.Medium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }

        Spacer(modifier = Modifier.height(14.dp))

        // ── Subject Cards ─────────────────────────────────
        Column(
            modifier = Modifier
                .padding(horizontal = 16.dp)
                .fillMaxWidth(),
            verticalArrangement = Arrangement.spacedBy(12.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            when (val state = courseState) {
                is CourseState.Loading -> {
                    Spacer(Modifier.height(32.dp))
                    CircularProgressIndicator(color = Primary)
                }
                is CourseState.Error -> {
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = state.message,
                        color = MaterialTheme.colorScheme.error
                    )
                    Spacer(Modifier.height(8.dp))
                    Button(onClick = { courseViewModel.loadCourses() }) {
                        Text("Retry")
                    }
                }
                is CourseState.Success -> {
                    if (state.courses.isEmpty()) {
                        Text(
                            "No courses found.",
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    } else {
                        val colors = listOf(
                            Color(0xFF4FA3B8),
                            Color(0xFF6FB26F),
                            Color(0xFF7B7BC8),
                            Color(0xFFE07B54)
                        )
                        state.courses.forEachIndexed { index, course ->
                            SubjectCard(
                                title = course.name,
                                subtitle = course.code,
                                color = colors[index % colors.size],
                                icon = Icons.Filled.AutoStories,
                                onBooksClick = { onBooksClick(course.code) },
                                onSheetsClick = { onSheetsClick(course.code) },
                                onQuizzesClick = { onQuizzesClick(course.code) },
                                onAssignmentsClick = { onAssignmentsClick(course.code) }
                            )
                        }
                    }
                }
            }
        }

        Spacer(modifier = Modifier.height(24.dp))
    }
}

// ── Info Card ─────────────────────────────────────────
@Composable
fun InfoCard(
    title: String,
    value: String,
    icon: ImageVector,
    gradientColors: List<Color>,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.shadow(
            elevation = 8.dp,
            shape = RoundedCornerShape(20.dp),
            ambientColor = gradientColors.first().copy(alpha = 0.3f),
            spotColor = gradientColors.first().copy(alpha = 0.4f)
        ),
        shape = RoundedCornerShape(20.dp),
        elevation = CardDefaults.cardElevation(0.dp)
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .background(Brush.linearGradient(gradientColors))
                .padding(16.dp)
        ) {
            Column {
                Box(
                    modifier = Modifier
                        .size(40.dp)
                        .background(Color.White.copy(alpha = 0.25f), CircleShape),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        imageVector = icon,
                        contentDescription = null,
                        tint = Color.White,
                        modifier = Modifier.size(22.dp)
                    )
                }
                Spacer(modifier = Modifier.height(12.dp))
                Text(
                    text = value,
                    fontSize = 28.sp,
                    fontWeight = FontWeight.Bold,
                    color = Color.White
                )
                Spacer(modifier = Modifier.height(2.dp))
                Text(
                    text = title,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Medium,
                    color = Color.White.copy(alpha = 0.85f),
                    lineHeight = 16.sp
                )
            }
        }
    }
}

// ── Subject Card ──────────────────────────────────────
@Composable
fun SubjectCard(
    title: String,
    subtitle: String,
    color: Color,
    icon: ImageVector,
    onBooksClick: () -> Unit = {},
    onSheetsClick: () -> Unit = {},
    onQuizzesClick: () -> Unit = {},
    onAssignmentsClick: () -> Unit = {}
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .shadow(
                elevation = 6.dp,
                shape = RoundedCornerShape(20.dp),
                ambientColor = color.copy(alpha = 0.2f),
                spotColor = color.copy(alpha = 0.25f)
            ),
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        ),
        elevation = CardDefaults.cardElevation(0.dp)
    ) {
        Column {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(color)
                    .padding(horizontal = 18.dp, vertical = 18.dp)
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(14.dp)
//                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Box(
                        modifier = Modifier
                            .size(46.dp)
                            .background(Color.White.copy(alpha = 0.2f), CircleShape)
                            .border(1.5.dp, Color.White.copy(alpha = 0.35f), CircleShape),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(
                            imageVector = icon,
                            contentDescription = null,
                            tint = Color.White,
                            modifier = Modifier.size(24.dp)
                        )
                    }
                    Column {
                        Text(
                            text = title,
                            color = Color.White,
                            fontSize = 16.sp,
                            fontWeight = FontWeight.Bold,
                            lineHeight = 20.sp
                        )
                        Spacer(modifier = Modifier.height(2.dp))
                        Text(
                            text = subtitle,
                            color = Color.White.copy(alpha = 0.8f),
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Normal
                        )
                    }
                }
            }

            // ── Scrollable action row with 5 chips
            androidx.compose.foundation.lazy.LazyRow(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 14.dp, vertical = 12.dp),
//                horizontalArrangement = Arrangement.spacedBy(8.dp)
                horizontalArrangement = Arrangement.spacedBy(20.dp, Alignment.CenterHorizontally),
                contentPadding = PaddingValues(horizontal = 0.dp)
            ) {
                item {
                    ActionChip(
                        label = "Books",
                        icon = Icons.Filled.MenuBook,
                        accentColor = color,
                        onClick = onBooksClick
                    )
                }
                item {
                    ActionChip(
                        label = "Sheets",
                        icon = Icons.Filled.LibraryBooks,
                        accentColor = color,
                        onClick = onSheetsClick
                    )
                }
                item {
                    ActionChip(
                        label = "Quizzes",
                        icon = Icons.Filled.Quiz,
                        accentColor = color,
                        onClick = onQuizzesClick
                    )
                }
                item {
                    ActionChip(
                        label = "Assign",
                        icon = Icons.Filled.Assignment,
                        accentColor = color,
                        onClick = onAssignmentsClick
                    )
                }
            }
        }
    }
}

// ── Action Chip ───────────────────────────────────────
@Composable
fun ActionChip(
    label: String,
    icon: ImageVector,
    accentColor: Color,
    modifier: Modifier = Modifier,
    onClick: () -> Unit
) {
    val interactionSource = remember { MutableInteractionSource() }
    val isPressed by interactionSource.collectIsPressedAsState()
    val scale by animateFloatAsState(
        targetValue = if (isPressed) 0.94f else 1f,
        animationSpec = tween(durationMillis = 80),
        label = "chipScale"
    )

    Box(
        modifier = modifier
            .scale(scale)
            .clip(RoundedCornerShape(12.dp))
            .background(accentColor.copy(alpha = 0.10f))
            .border(
                width = 1.dp,
                color = accentColor.copy(alpha = 0.25f),
                shape = RoundedCornerShape(12.dp)
            )
            .clickable(
                interactionSource = interactionSource,
                indication = null,
                onClick = onClick
            )
            .padding(vertical = 9.dp, horizontal = 6.dp),
        contentAlignment = Alignment.Center
    ) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(4.dp)
        ) {
            Icon(
                imageVector = icon,
                contentDescription = label,
                tint = accentColor,
                modifier = Modifier.size(18.dp)
            )
            Text(
                text = label,
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
                color = accentColor
            )
        }
    }
}