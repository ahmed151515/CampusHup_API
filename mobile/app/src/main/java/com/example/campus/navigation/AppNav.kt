package com.example.campus.navigation

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountCircle
import androidx.compose.material.icons.filled.Book
import androidx.compose.material.icons.filled.Chat
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.LibraryBooks
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material.icons.filled.Quiz
import androidx.compose.material.icons.filled.School
import androidx.compose.material.icons.filled.Assignment
import androidx.compose.material.icons.outlined.Book
import androidx.compose.material.icons.outlined.Chat
import androidx.compose.material.icons.outlined.Home
import androidx.compose.material.icons.outlined.LibraryBooks
import androidx.compose.material.icons.outlined.Assignment
import androidx.compose.material.icons.outlined.Quiz
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Button
import androidx.compose.material3.DrawerValue
import androidx.compose.material3.FabPosition
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalDrawerSheet
import androidx.compose.material3.ModalNavigationDrawer
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.rememberDrawerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.ViewModelProvider
import androidx.activity.ComponentActivity
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.example.campus.CampusHubApp
import com.example.campus.HomeScreen
import com.example.campus.LoginScreen
import com.example.campus.R
import com.example.campus.quiz.logic.QuizDetailState
import com.example.campus.quiz.logic.QuizViewModel
import com.example.campus.quiz.ui.QuizListScreen
import com.example.campus.quiz.ui.QuizScreen
import com.example.campus.quiz.ui.ResultScreen
import com.example.campus.quiz.ui.ReviewScreen
import com.example.campus.sheet.ui.SheetEditorScreen
// import com.example.campus.sheet.ui.SheetsScreen
// import com.example.campus.sheet.logic.SheetsViewModel
import com.example.campus.account.logic.AccountScreenRoute
import com.example.campus.ai.ui.AiChatScreen
import com.example.campus.ai.ui.FloatingAiButton
import com.example.campus.ai.logic.AiChatViewModel
import com.example.campus.announcement.ui.AnnouncementsScreen
import com.example.campus.assignment.logic.AssignmentsViewModel
import com.example.campus.assignment.ui.AssignmentDetailScreen
import com.example.campus.assignment.ui.AssignmentsScreen
import com.example.campus.book.logic.BooksViewModel
import com.example.campus.book.model.NotificationsDetails
import com.example.campus.book.model.NotificationType
import com.example.campus.book.ui.BookReaderScreen
import com.example.campus.assignment.ui.AllAssignmentsScreen
import com.example.campus.book.ui.AllBooksScreen
import com.example.campus.course.logic.CourseViewModel
import com.example.campus.book.ui.BookScreen.BooksScreen
import com.example.campus.chat.logic.ChatViewModel
import com.example.campus.chat.logic.CommunityViewModel
import com.example.campus.chat.model.GroupModel
import com.example.campus.chat.ui.ChatScreen
import com.example.campus.chat.ui.CommunityScreen
import com.example.campus.core.model.Assignment
import com.example.campus.notification.ui.NotificationScreen
import com.example.campus.register.RegisterSubjectsScreen
import com.example.campus.navigation.decodeFromRoute
import com.example.campus.ui.theme.LocalIsDarkTheme
import com.example.campus.ui.theme.LocalThemeToggle
import com.example.campus.util.CampusHubTopBar
import kotlinx.coroutines.launch

// ── Bottom navigation items ───────────────────────────────────────────────────

data class BottomNavItem(
    val label: String,
    val route: String,
    val selectedIcon: ImageVector,
    val unselectedIcon: ImageVector
)

val bottomNavItems = listOf(
    BottomNavItem("Home",      Routes.HomeScreen.route,      Icons.Filled.Home,         Icons.Outlined.Home),
    BottomNavItem("Assignments", Routes.AllAssignmentsScreen.route,    Icons.Filled.Assignment, Icons.Outlined.Assignment),
    BottomNavItem("Community", Routes.CommunityScreen.route, Icons.Filled.Chat,         Icons.Outlined.Chat),
    BottomNavItem("Books",     Routes.AllBooksScreen.route,  Icons.Filled.Book,         Icons.Outlined.Book),
)

private val mainRoutes = setOf(
    Routes.HomeScreen.route,
    Routes.AllAssignmentsScreen.route,
    Routes.CommunityScreen.route,
    Routes.AllBooksScreen.route,
)

// Returns true if the current route is one of the main (bottom-bar) screens
private fun isMainRoute(route: String?) =
    route == Routes.HomeScreen.route ||
    route == Routes.AllAssignmentsScreen.route ||
    route == Routes.CommunityScreen.route ||
    route == Routes.AllBooksScreen.route ||
    (route?.startsWith("bookScreen/") == true)

// ── Drawer menu items ─────────────────────────────────────────────────────────

data class DrawerMenuItem(
    val label: String,
    val route: String,
    val icon: ImageVector
)

val drawerMenuItems = listOf(
    DrawerMenuItem("Notifications", Routes.NotificationScreen.route, Icons.Filled.Notifications),
    DrawerMenuItem("Account",       Routes.AccountScreen.route,      Icons.Filled.AccountCircle),
    DrawerMenuItem("Register Subjects", Routes.RegisterSubjectsScreen.route, Icons.Filled.School),
    DrawerMenuItem("Attendance",    Routes.AttendanceScreen.route,   Icons.Filled.Assignment),
)

// ── Main navigation composable ────────────────────────────────────────────────

@Composable
fun AppNav() {
    val navController = rememberNavController()
    val drawerState = rememberDrawerState(initialValue = DrawerValue.Closed)
    val scope = rememberCoroutineScope()

    val navBackStackEntry by navController.currentBackStackEntryAsState()
    val currentRoute = navBackStackEntry?.destination?.route
    val showBars = isMainRoute(currentRoute)
    val showFab = currentRoute != Routes.LoginScreen.route &&
        currentRoute != Routes.AiChatScreen.route &&
        currentRoute != Routes.ChatScreen.route &&
        currentRoute != Routes.QuizScreen.route &&
        currentRoute != Routes.RegisterSubjectsScreen.route &&
        currentRoute != Routes.AttendanceScreen.route &&
        currentRoute != Routes.SheetEditorScreen.route
    val themeToggle = LocalThemeToggle.current
    val isDark = LocalIsDarkTheme.current

    ModalNavigationDrawer(
        drawerState = drawerState,
        gesturesEnabled = showBars,
        drawerContent = {
            ModalDrawerSheet(
                modifier = Modifier.width(280.dp),
                drawerContainerColor = MaterialTheme.colorScheme.surface
            ) {
                // ── Drawer Header ──
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(MaterialTheme.colorScheme.primary)
                        .padding(horizontal = 20.dp, vertical = 28.dp)
                ) {
                    Column {
                        Text(
                            text = "Campus Hub",
                            fontSize = 24.sp,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.onPrimary
                        )
                        Spacer(modifier = Modifier.height(4.dp))
                        Text(
                            text = "Student Portal",
                            fontSize = 14.sp,
                            color = MaterialTheme.colorScheme.onPrimary.copy(alpha = 0.8f)
                        )
                    }
                }

                Spacer(modifier = Modifier.height(12.dp))

                // ── Drawer Items ──
                drawerMenuItems.forEach { item ->
                    val isSelected = currentRoute == item.route
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 12.dp, vertical = 2.dp)
                            .clip(RoundedCornerShape(12.dp))
                            .background(
                                if (isSelected) MaterialTheme.colorScheme.primaryContainer
                                else MaterialTheme.colorScheme.surface
                            )
                            .clickable {
                                scope.launch { drawerState.close() }
                                navController.navigate(item.route) {
                                    launchSingleTop = true
                                }
                            }
                            .padding(horizontal = 16.dp, vertical = 14.dp)
                    ) {
                        Icon(
                            imageVector = item.icon,
                            contentDescription = item.label,
                            tint = if (isSelected) MaterialTheme.colorScheme.primary
                                   else MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.size(24.dp)
                        )
                        Spacer(modifier = Modifier.width(16.dp))
                        Text(
                            text = item.label,
                            style = MaterialTheme.typography.bodyLarge,
                            color = if (isSelected) MaterialTheme.colorScheme.primary
                                    else MaterialTheme.colorScheme.onSurface,
                            fontWeight = if (isSelected) FontWeight.SemiBold else FontWeight.Normal
                        )
                    }
                }

                // ── Spacer to push theme toggle to bottom ──
                Spacer(modifier = Modifier.weight(1f))

                HorizontalDivider(
                    color = MaterialTheme.colorScheme.outlineVariant,
                    modifier = Modifier.padding(horizontal = 20.dp)
                )

                // ── Theme Toggle ──
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 20.dp, vertical = 16.dp)
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(
                            text = if (isDark) "\uD83C\uDF19" else "\u2600\uFE0F",
                            fontSize = 20.sp
                        )
                        Spacer(modifier = Modifier.width(12.dp))
                        Text(
                            text = "Dark Mode",
                            style = MaterialTheme.typography.bodyLarge,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                    }
                    Switch(
                        checked = isDark,
                        onCheckedChange = { themeToggle() },
                        colors = SwitchDefaults.colors(
                            checkedThumbColor = MaterialTheme.colorScheme.primary,
                            checkedTrackColor = MaterialTheme.colorScheme.primaryContainer
                        )
                    )
                }

                Spacer(modifier = Modifier.height(12.dp))
            }
        }
    ) {
        Scaffold(
            topBar = {
                if (showBars) {
                    CampusHubTopBar(
                        onMenuClick = {
                            scope.launch { drawerState.open() }
                        },
                        onNotificationClick = {
                            navController.navigate(Routes.NotificationScreen.route) {
                                launchSingleTop = true
                            }
                        },
                        onAvatarClick = {
                            navController.navigate(Routes.AccountScreen.route) {
                                launchSingleTop = true
                            }
                        }
                    )
                }
            },
            bottomBar = {
                if (showBars) {
                    NavigationBar(
                        containerColor = MaterialTheme.colorScheme.surface,
                        tonalElevation = 4.dp
                    ) {
                        bottomNavItems.forEach { item ->
                            val selected = currentRoute == item.route
                            NavigationBarItem(
                                selected = selected,
                                onClick = {
                                    navController.navigate(item.route) {
                                        popUpTo(navController.graph.findStartDestination().id) {
                                            saveState = true
                                        }
                                        launchSingleTop = true
                                        restoreState = true
                                    }
                                },
                                icon = {
                                    Icon(
                                        imageVector = if (selected) item.selectedIcon else item.unselectedIcon,
                                        contentDescription = item.label
                                    )
                                },
                                label = { Text(item.label) },
                                colors = NavigationBarItemDefaults.colors(
                                    selectedIconColor = MaterialTheme.colorScheme.primary,
                                    selectedTextColor = MaterialTheme.colorScheme.primary,
                                    indicatorColor = MaterialTheme.colorScheme.primaryContainer,
                                    unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                                    unselectedTextColor = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            )
                        }
                    }
                }
            },
            containerColor = MaterialTheme.colorScheme.background,
            floatingActionButton = {
                if(showFab){
                    FloatingAiButton(navController = navController)
                }
            },
            floatingActionButtonPosition = FabPosition.End

        ) { innerPadding ->

            NavHost(
                navController = navController,
                startDestination = Routes.LoginScreen.route,
                modifier = Modifier.padding(innerPadding)
            ) {

                composable(Routes.LoginScreen.route) {
                    LoginScreen(
                        onSignInClick = {
                            navController.navigate(Routes.HomeScreen.route) {
                                popUpTo(Routes.LoginScreen.route) { inclusive = true }
                            }
                        }
                    )
                }

                composable(Routes.HomeScreen.route) {
                    HomeScreen(
                        onBooksClick = { courseCode ->
                            navController.navigate(Routes.BookScreen.createRoute(courseCode)) {
                                launchSingleTop = true
                            }
                        },
                        onSheetsClick = { _ ->
                            navController.navigate(Routes.AllAssignmentsScreen.route) {
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        onQuizzesClick = { courseCode ->
                            navController.navigate(
                                Routes.QuizListScreen.createRoute(courseCode)
                            ) {
                                launchSingleTop = true
                            }
                        },
                        onAssignmentsClick = { courseCode ->
                            navController.navigate(
                                Routes.AssignmentsScreen.createRoute(courseCode)
                            )
                        }
                    )
                }

                composable(Routes.NotificationScreen.route) {
                    val sampleNotifications = listOf(
                        NotificationsDetails(NotificationType.quiz, "Image Processing"),
                        NotificationsDetails(NotificationType.sheet, "Compiler Design"),
                        NotificationsDetails(NotificationType.quiz, "Advanced Database"),
                    )
                    NotificationScreen(
                        notifications = sampleNotifications,
                        navController = navController
                    )
                }

                composable(Routes.AccountScreen.route) {
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    AccountScreenRoute(
                        navController = navController,
                        repository = app.repository
                    )
                }

                composable(Routes.AllBooksScreen.route) {
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    val courseViewModel: com.example.campus.course.logic.CourseViewModel = viewModel(
                        factory = object : androidx.lifecycle.ViewModelProvider.Factory {
                            override fun <T : androidx.lifecycle.ViewModel> create(modelClass: Class<T>): T {
                                @Suppress("UNCHECKED_CAST")
                                return com.example.campus.course.logic.CourseViewModel(app.repository) as T
                            }
                        }
                    )
                    AllBooksScreen(
                        courseViewModel = courseViewModel,
                        onCourseClick = { courseCode ->
                            navController.navigate(Routes.BookScreen.createRoute(courseCode))
                        }
                    )
                }

                composable(
                    route = Routes.BookScreen.route,
                    arguments = listOf(navArgument("courseCode") { type = NavType.StringType })
                ) { backStackEntry ->
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    val courseCode = backStackEntry.arguments?.getString("courseCode") ?: ""
                    val booksViewModel: BooksViewModel = viewModel(
                        key = "books_$courseCode",
                        factory = BooksViewModel.Factory(app.repository, courseCode)
                    )
                    BooksScreen(
                        viewModel = booksViewModel,
                        onCardClick = { pdfUrl ->
                            navController.navigate(Routes.BookReaderScreen.createRoute(pdfUrl))
                        },
                        onBack = { navController.popBackStack() }
                    )
                }

                composable(
                    route = Routes.BookReaderScreen.route,
                    arguments = listOf(navArgument("pdfUrl") { type = NavType.StringType })
                ) { backStackEntry ->
                    val pdfUrl = backStackEntry.arguments?.getString("pdfUrl")
                        ?.let { java.net.URLDecoder.decode(it, "UTF-8") } ?: ""
                    BookReaderScreen(
                        pdfUrl = pdfUrl,
                        onBack = { navController.popBackStack() },
                        navController = navController
                    )
                }

                // QuizListScreen
                composable(
                    route = Routes.QuizListScreen.route,
                    arguments = listOf(
                        navArgument("courseCode") { type = NavType.StringType }
                    )
                ) { backStackEntry ->
                    val courseCode = backStackEntry.arguments?.getString("courseCode") ?: ""
                    QuizListScreen(
                        courseCode = courseCode,
                        onQuizClick = { quizId ->
                            navController.navigate(
                                Routes.QuizScreen.createRoute(courseCode, quizId)
                            )
                        }
                    )
                }

// QuizScreen — ViewModel is managed inside QuizScreen.kt with the same key
                composable(
                    route = Routes.QuizScreen.route,
                    arguments = listOf(
                        navArgument("courseCode") { type = NavType.StringType },
                        navArgument("quizId")     { type = NavType.IntType }
                    )
                ) { backStackEntry ->
                    val courseCode = backStackEntry.arguments?.getString("courseCode") ?: ""
                    val quizId     = backStackEntry.arguments?.getInt("quizId") ?: 0

                    QuizScreen(
                        courseCode = courseCode,
                        quizId = quizId,
                        onSubmitted = { _ ->
                            navController.navigate(
                                Routes.QuizResultScreen.createRoute(courseCode)
                            ) {
                                popUpTo(Routes.QuizScreen.route) { inclusive = true }
                            }
                        },
                        onBack = { navController.popBackStack() }
                    )
                }

                composable(
                    route = Routes.QuizResultScreen.route,
                    arguments = listOf(
                        navArgument("courseCode") { type = NavType.StringType }
                    )
                ) { backStackEntry ->
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    val activity = context as ComponentActivity
                    val courseCode = backStackEntry.arguments?.getString("courseCode") ?: ""

                    val quizViewModel: QuizViewModel = viewModel(
                        viewModelStoreOwner = activity,
                        key = "quiz_${courseCode}",
                        factory = object : ViewModelProvider.Factory {
                            override fun <T : androidx.lifecycle.ViewModel> create(modelClass: Class<T>): T {
                                @Suppress("UNCHECKED_CAST")
                                return QuizViewModel(app.repository, courseCode) as T
                            }
                        }
                    )

                    val detailState by quizViewModel.detailState.collectAsStateWithLifecycle()

                    val submittedState = detailState as? QuizDetailState.Submitted

                    if (submittedState != null) {
                        ResultScreen(
                            quiz = submittedState.quiz,
                            result = submittedState.result,
                            onSeeResults = {
                                navController.navigate(
                                    Routes.ReviewScreen.createRoute(courseCode)
                                )
                            },
                            onBackHome = {
                                quizViewModel.resetDetail()
                                navController.navigate(Routes.HomeScreen.route) {
                                    popUpTo(Routes.HomeScreen.route) { inclusive = false }
                                }
                            }
                        )
                    } else {
                        Box(
                            modifier = Modifier.fillMaxSize(),
                            contentAlignment = Alignment.Center
                        ) {
                            CircularProgressIndicator()
                        }
                    }
                }

                composable(
                    route = Routes.ReviewScreen.route,
                    arguments = listOf(
                        navArgument("courseCode") { type = NavType.StringType }
                    )
                ) { backStackEntry ->
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    val activity = context as ComponentActivity
                    val courseCode = backStackEntry.arguments?.getString("courseCode") ?: ""

                    val quizViewModel: QuizViewModel = viewModel(
                        viewModelStoreOwner = activity,
                        key = "quiz_${courseCode}",
                        factory = object : ViewModelProvider.Factory {
                            override fun <T : androidx.lifecycle.ViewModel> create(modelClass: Class<T>): T {
                                @Suppress("UNCHECKED_CAST")
                                return QuizViewModel(app.repository, courseCode) as T
                            }
                        }
                    )

                    val detailState by quizViewModel.detailState.collectAsStateWithLifecycle()
                    val answers by quizViewModel.answers.collectAsStateWithLifecycle()

                    val submittedState = detailState as? QuizDetailState.Submitted

                    if (submittedState != null) {
                        ReviewScreen(
                            quiz = submittedState.quiz,
                            selectedAnswers = answers,
                            onFinish = {
                                quizViewModel.resetDetail()
                                navController.navigate(Routes.HomeScreen.route) {
                                    popUpTo(Routes.HomeScreen.route) { inclusive = false }
                                }
                            },
                            onPrevious = { navController.popBackStack() }
                        )
                    } else {
                        Box(
                            modifier = Modifier.fillMaxSize(),
                            contentAlignment = Alignment.Center
                        ) {
                            CircularProgressIndicator()
                        }
                    }
                }

                composable(Routes.AllAssignmentsScreen.route) {
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    val activity = context as ComponentActivity

                    val courseViewModel: CourseViewModel = viewModel(
                        viewModelStoreOwner = activity,
                        key = "courseViewModel",
                        factory = object : ViewModelProvider.Factory {
                            override fun <T : androidx.lifecycle.ViewModel> create(modelClass: Class<T>): T {
                                @Suppress("UNCHECKED_CAST")
                                return CourseViewModel(app.repository) as T
                            }
                        }
                    )

                    AllAssignmentsScreen(
                        courseViewModel = courseViewModel,
                        onCourseClick = { courseCode ->
                            navController.navigate(Routes.AssignmentsScreen.createRoute(courseCode))
                        }
                    )
                }

                // SheetEditorScreen removed
                composable(Routes.CommunityScreen.route) {
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    val communityViewModel: CommunityViewModel = viewModel(
                        factory = CommunityViewModel.Factory(app.repository)
                    )
                    val communityState by communityViewModel.state.collectAsStateWithLifecycle()
                    when (val s = communityState) {
                        is com.example.campus.chat.logic.CommunityState.Loading -> {
                            Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                                CircularProgressIndicator()
                            }
                        }
                        is com.example.campus.chat.logic.CommunityState.Error -> {
                            Column(
                                modifier = Modifier.fillMaxSize(),
                                horizontalAlignment = Alignment.CenterHorizontally,
                                verticalArrangement = Arrangement.Center
                            ) {
                                Text(text = s.message, color = MaterialTheme.colorScheme.error)
                                Spacer(modifier = Modifier.height(12.dp))
                                Button(onClick = { communityViewModel.loadGroups() }) {
                                    Text("Retry")
                                }
                            }
                        }
                        is com.example.campus.chat.logic.CommunityState.Success -> {
                            val groups = s.groups.map { g ->
                                GroupModel(g.courseCode, "", g.courseName, "", "")
                            }
                            CommunityScreen(
                                groups = groups,
                                onGroupClick = { group ->
                                    navController.navigate(
                                        Routes.ChatScreen.createRoute(
                                            groupId   = group.id,
                                            groupName = group.groupName
                                        )
                                    )
                                }
                            )
                        }
                    }
                }

                composable(
                    route = Routes.ChatScreen.route,
                    arguments = listOf(
                        navArgument("groupId")   { type = NavType.StringType },
                        navArgument("groupName") { type = NavType.StringType }
                    )
                ) { backStackEntry ->
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    val groupId   = backStackEntry.arguments?.getString("groupId")   ?: ""
                    val groupName = backStackEntry.arguments?.getString("groupName")?.decodeFromRoute() ?: ""
                    val chatViewModel: ChatViewModel = viewModel(
                        key = "chat_$groupId",
                        factory = ChatViewModel.Factory(groupId, app.repository)
                    )
                    ChatScreen(
                        groupId   = groupId,
                        groupName = groupName,
                        onBack    = { navController.popBackStack() },
                        viewModel = chatViewModel
                    )
                }

                composable(Routes.RegisterSubjectsScreen.route) {
                    RegisterSubjectsScreen()
                }

                composable(Routes.AttendanceScreen.route) {
                    com.example.campus.attendance.ui.AttendanceScreen()
                }

                composable(Routes.AiChatScreen.route) {
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    val aiViewModel: AiChatViewModel = viewModel(
                        factory = AiChatViewModel.Factory(app.repository)
                    )
                    AiChatScreen(
                        navController = navController,
                        viewModel = aiViewModel
                    )
                }

                // ── Announcements ──────────────────────────────────────
                composable(
                    route = Routes.AnnouncementsScreen.route,
                    arguments = listOf(navArgument("courseCode") { type = NavType.StringType })
                ) { backStackEntry ->
                    val courseCode = backStackEntry.arguments?.getString("courseCode") ?: ""
                    AnnouncementsScreen(
                        courseCode = courseCode,
                        onBack = { navController.popBackStack() }
                    )
                }

                // ── Assignments ────────────────────────────────────────
                composable(
                    route = Routes.AssignmentsScreen.route,
                    arguments = listOf(navArgument("courseCode") { type = NavType.StringType })
                ) { backStackEntry ->
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    val courseCode = backStackEntry.arguments?.getString("courseCode") ?: ""
                    val assignmentsViewModel: AssignmentsViewModel = viewModel(
                        key = "assignments_$courseCode",
                        factory = AssignmentsViewModel.Factory(app.repository, courseCode)
                    )
                    // We store selected assignment in nav back stack via savedStateHandle
                    AssignmentsScreen(
                        viewModel = assignmentsViewModel,
                        onBack = { navController.popBackStack() },
                        onAssignmentClick = { assignment ->
                            navController.currentBackStackEntry
                                ?.savedStateHandle
                                ?.set("selected_assignment", assignment)
                            navController.navigate(
                                Routes.AssignmentDetailScreen.createRoute(courseCode, assignment.id)
                            )
                        }
                    )
                }

                composable(
                    route = Routes.AssignmentDetailScreen.route,
                    arguments = listOf(
                        navArgument("courseCode")   { type = NavType.StringType },
                        navArgument("assignmentId") { type = NavType.IntType }
                    )
                ) { backStackEntry ->
                    val context = LocalContext.current
                    val app = context.applicationContext as CampusHubApp
                    val courseCode = backStackEntry.arguments?.getString("courseCode") ?: ""
                    val assignment = navController.previousBackStackEntry
                        ?.savedStateHandle
                        ?.get<Assignment>("selected_assignment")
                    val assignmentsViewModel: AssignmentsViewModel = viewModel(
                        key = "assignments_$courseCode",
                        factory = AssignmentsViewModel.Factory(app.repository, courseCode)
                    )
                    if (assignment != null) {
                        AssignmentDetailScreen(
                            assignment = assignment,
                            viewModel = assignmentsViewModel,
                            onBack = { navController.popBackStack() }
                        )
                    }
                }
            }
        }
    }
}