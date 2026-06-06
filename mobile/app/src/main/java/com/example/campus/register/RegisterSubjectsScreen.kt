package com.example.campus.register

import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import com.example.campus.RegisterSubjects.model.Semester
import com.example.campus.RegisterSubjects.ui.registered.RegisteredSubjectsScreen
import com.example.campus.RegisterSubjects.ui.registration.SubjectRegistrationScreen

/**
 * Entry-point composable for the "Register Subjects" feature reachable from
 * the navigation drawer / Account screen.
 *
 * Flow:
 *  1. Start → [RegisteredSubjectsScreen]  (shows already-registered subjects)
 *  2. Tap "Register" → [SubjectRegistrationScreen]  (pick subjects for a semester)
 *  3. Save / Back  → back to [RegisteredSubjectsScreen]
 */
@Composable
fun RegisterSubjectsScreen() {
    var registrationSemester by rememberSaveable { mutableStateOf<Semester?>(null) }

    if (registrationSemester == null) {
        // ── Step 1: show registered subjects ──────────────────────────────────
        RegisteredSubjectsScreen(
            onRegisterClick = { semester ->
                registrationSemester = semester
            }
        )
    } else {
        // ── Step 2: subject selection for the chosen semester ─────────────────
        SubjectRegistrationScreen(
            initialSemester = registrationSemester!!,
            onBack = {
                registrationSemester = null   // return to registered-subjects view
            }
        )
    }
}
