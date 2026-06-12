// ============================================================
//  main.js  –  CampusHub Integration Test Runner
//
//  Usage:
//    node --experimental-vm-modules main.js
//  OR (Node 18+, ESM):
//    node main.js
//
//  Dependencies (zero npm packages needed for core tests):
//    - Node 18+  (built-in fetch + FormData)
//    - Optional: npm install form-data  (not used; we use built-in FormData)
// ============================================================
import { login, PERSONAS, printReport, record, BASE_URL } from "./config.js";

import { run as runAuth        } from "./auth.test.js";
import { run as runAccounts    } from "./accounts.test.js";
import { run as runCourses     } from "./courses.test.js";
import { run as runAttendance  } from "./attendance.test.js";
import { run as runContents    } from "./contents.test.js";
import { run as runAssignments } from "./assignments.test.js";
import { run as runQuiz        } from "./quiz.test.js";
import { run as runChat        } from "./chat.test.js";
import { run as runChatbot     } from "./chatbot.test.js";
import { run as runTeardown    } from "./teardown.js";

// ctx – shared mutable state passed between test modules
const ctx = {};

async function main() {
  console.log("========================================");
  console.log("  CampusHub API Integration Test Suite");
  console.log("  Base URL:", "https://campus-hup-api--ahmedarafa20044.replit.app");
  console.log("========================================\n");

  // ── Bootstrap: obtain tokens for all three personas ──────
  console.log("Logging in as all personas...");
  try {
    ctx.adminTokens   = await login(PERSONAS.admin);
    ctx.facultyTokens = await login(PERSONAS.faculty);
    ctx.studentTokens = await login(PERSONAS.student);
    console.log("  ✅  All logins successful\n");
  } catch (err) {
    console.error("  💥  FATAL: Could not log in –", err.message);
    console.error("  Make sure the server is running and credentials are correct.");
    process.exit(1);
  }

  // ── Schema ────────────────────────────────────────────────
  {
    console.log("\n===== SCHEMA =====");
    const res = await fetch(`${BASE_URL}/api/schema/?format=json`);
    record("GET /api/schema/", res.status, 200, await res.json().catch(() => null));
  }

  // ── Run modules sequentially ──────────────────────────────
  // Auth first (verifies login / blacklist mechanics)
  await runAuth(ctx);

  // Accounts (creates/cleans up disposable users & departments)
  await runAccounts(ctx);

  // Courses: MUST run before any course-scoped module.
  // Creates COURSE_CODE, assigns DR001 as lecturer, enrolls 202603001.
  await runCourses(ctx);

  // Course-scoped modules (all depend on ctx.courseCode being set)
  await runAttendance(ctx);
  await runContents(ctx);
  await runAssignments(ctx);
  await runQuiz(ctx);
  await runChat(ctx);

  // AI / chatbot (not course-scoped)
  await runChatbot(ctx);

  // Cleanup
  await runTeardown(ctx);

  // ── Final report ──────────────────────────────────────────
  printReport();
}

main().catch(err => {
  console.error("\n💥  Unexpected top-level error:", err);
  process.exit(1);
});
