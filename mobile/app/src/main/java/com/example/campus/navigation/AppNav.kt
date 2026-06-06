package com.example.campus.navigation

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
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
import androidx.compose.material.icons.outlined.Book
import androidx.compose.material.icons.outlined.Chat
import androidx.compose.material.icons.outlined.Home
import androidx.compose.material.icons.outlined.LibraryBooks
import androidx.compose.material.icons.outlined.Quiz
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
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.example.campus.HomeScreen
import com.example.campus.LoginScreen
import com.example.campus.quiz.ui.QuizListScreen
import com.example.campus.quiz.ui.QuizScreen
import com.example.campus.quiz.ui.ResultScreen
import com.example.campus.quiz.ui.ReviewScreen
import com.example.campus.sheet.ui.SheetEditorScreen
import com.example.campus.sheet.ui.SheetsScreen
import com.example.campus.sheet.logic.SheetsViewModel
import com.example.campus.account.ui.AccountScreen
import com.example.campus.ai.ui.AiChatScreen
import com.example.campus.ai.ui.FloatingAiButton
import com.example.campus.book.model.Book
import com.example.campus.book.model.NotificationsDetails
import com.example.campus.book.model.NotificationType
import com.example.campus.book.ui.BookReaderScreen
import com.example.campus.book.ui.BookScreen.BooksScreen
import com.example.campus.chat.model.GroupModel
import com.example.campus.chat.ui.ChatScreen
import com.example.campus.chat.ui.CommunityScreen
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
    BottomNavItem("Quiz",      Routes.QuizListScreen.route,  Icons.Filled.Quiz,         Icons.Outlined.Quiz),
    BottomNavItem("Sheets",    Routes.SheetsScreen.route,    Icons.Filled.LibraryBooks, Icons.Outlined.LibraryBooks),
    BottomNavItem("Community", Routes.CommunityScreen.route, Icons.Filled.Chat,         Icons.Outlined.Chat),
    BottomNavItem("Books",     Routes.BookScreen.route,      Icons.Filled.Book,         Icons.Outlined.Book),
)

private val mainRoutes = setOf(
    Routes.HomeScreen.route,
    Routes.QuizListScreen.route,
    Routes.SheetsScreen.route,
    Routes.CommunityScreen.route,
    Routes.BookScreen.route,
)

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
)

// ── Main navigation composable ────────────────────────────────────────────────

@Composable
fun AppNav() {
    val navController = rememberNavController()
    val sheetsViewModel: SheetsViewModel = viewModel()
    val drawerState = rememberDrawerState(initialValue = DrawerValue.Closed)
    val scope = rememberCoroutineScope()

    val navBackStackEntry by navController.currentBackStackEntryAsState()
    val currentRoute = navBackStackEntry?.destination?.route
    val showBars = currentRoute in mainRoutes
    val showFab = currentRoute != Routes.LoginScreen.route && currentRoute != Routes.AiChatScreen.route && currentRoute != Routes.ChatScreen.route && currentRoute != Routes.QuizScreen.route && currentRoute != Routes.RegisterSubjectsScreen.route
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
                        onBooksClick = {
                            navController.navigate(Routes.BookScreen.route) {
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        onSheetsClick = {
                            navController.navigate(Routes.SheetsScreen.route) {
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        onQuizzesClick = {
                            navController.navigate(Routes.QuizListScreen.route) {
                                launchSingleTop = true
                                restoreState = true
                            }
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
                    AccountScreen(
                        AccountImageURL = "",
                        AccountName = "Student Name",
                        AccountID = "20210001",
                        Major = "Computer Science",
                        Advisor = "Dr. Smith",
                        onClick = {
                            navController.navigate(Routes.RegisterSubjectsScreen.route)
                        },
                        navController = navController
                    )
                }

                composable(Routes.BookScreen.route) {
                    val sampleBooks = listOf(
                        Book("Introduction to Algorithms", "CLRS", "CS", "", ""),
                        Book("Clean Code", "Robert Martin", "SE", "", ""),
                        Book("Compiler Principles", "Aho", "CS", "", ""),
                    )
                    BooksScreen(
                        books = sampleBooks,
                        onCardClick = {
                            navController.navigate(Routes.BookReaderScreen.route)
                        }
                    )
                }

                composable(Routes.BookReaderScreen.route) {
                    BookReaderScreen(
                        onBack = { navController.popBackStack() },
                        navController = navController
                    )
                }

                composable(Routes.QuizListScreen.route) {
                    QuizListScreen(
                        onQuizClick = { quizId ->
                            navController.navigate(Routes.QuizScreen.route)
                        }
                    )
                }

                composable(Routes.QuizScreen.route) {
                    QuizScreen(
                        onNext = { navController.navigate(Routes.QuizResultScreen.route) },
                        onPrevious = { navController.popBackStack() }
                    )
                }

                composable(Routes.QuizResultScreen.route) {
                    ResultScreen(
                        onSeeResults = { navController.navigate(Routes.ReviewScreen.route) },
                        onBackHome = {
                            navController.navigate(Routes.HomeScreen.route) {
                                popUpTo(Routes.HomeScreen.route) { inclusive = false }
                            }
                        }
                    )
                }

                composable(Routes.ReviewScreen.route) {
                    ReviewScreen(
                        onFinish = {
                            navController.navigate(Routes.HomeScreen.route) {
                                popUpTo(Routes.HomeScreen.route) { inclusive = false }
                            }
                        },
                        onPrevious = { navController.popBackStack() }
                    )
                }

                composable(Routes.SheetsScreen.route) {
                    SheetsScreen(
                        viewModel = sheetsViewModel,
                        onSheetClick = {
                            navController.navigate(Routes.SheetEditorScreen.route)
                        }
                    )
                }

                composable(Routes.SheetEditorScreen.route) {
                    SheetEditorScreen(viewModel = sheetsViewModel)
                }

                composable(Routes.CommunityScreen.route) {
                    val sampleGroups = listOf(
                        GroupModel("1", "", "Image Processing", "See you tomorrow", "10:30"),
                        GroupModel("2", "", "Compiler Design", "The exam is next week", "09:15"),
                        GroupModel("3", "", "Advanced Database", "Check the assignment", "Yesterday"),
                    )
                    CommunityScreen(
                        groups = sampleGroups,
                        onGroupClick = { group ->
                            navController.navigate(
                                Routes.ChatScreen.createRoute(
                                    groupId = group.id,
                                    groupName = group.groupName
                                )
                            )
                        }
                    )
                }

                composable(
                    route = Routes.ChatScreen.route,
                    arguments = listOf(
                        navArgument("groupId")   { type = NavType.StringType },
                        navArgument("groupName") { type = NavType.StringType }
                    )
                ) { backStackEntry ->
                    val groupId   = backStackEntry.arguments?.getString("groupId")   ?: ""
                    val groupName = backStackEntry.arguments?.getString("groupName")?.decodeFromRoute() ?: ""
                    ChatScreen(
                        groupId   = groupId,
                        groupName = groupName,
                        onBack    = { navController.popBackStack() }
                    )
                }

                composable(Routes.RegisterSubjectsScreen.route) {
                    RegisterSubjectsScreen()
                }

                composable(Routes.AiChatScreen.route) {
                    AiChatScreen(
                        navController = navController
                    )
                }
            }
        }
    }
}