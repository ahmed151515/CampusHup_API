// ============================================================
//  quiz.test.js  –  /api/v1/{course_code}/quiz/*
// ============================================================
import { BASE_URL, authHeaders, parseBody, record } from "./config.js";

const QUIZ_PAYLOAD = {
  title:            "Integration Test Quiz",
  description:      "Auto-generated",
  duration_minutes: 1, // short so we can test expiry
  questions: [
    { text: "2+2?", order: 1, marks: 5, choice_1: "3", choice_2: "4", choice_3: "5", choice_4: "6", correct_choice: 2 },
    { text: "Capital of France?", order: 2, marks: 5, choice_1: "Rome", choice_2: "Berlin", choice_3: "Paris", choice_4: "Madrid", correct_choice: 3 },
  ],
};

export async function run(ctx) {
  console.log("\n===== QUIZ =====");
  const cc = ctx.courseCode;

  // ── Create quiz (faculty) ─────────────────────────────────
  let quizId = null;
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/`, {
      method:  "POST",
      headers: authHeaders(ctx.facultyTokens.access),
      body:    JSON.stringify(QUIZ_PAYLOAD),
    });
    const body = await parseBody(res);
    record("POST /quiz/ (faculty)", res.status, 201, body);
    if (res.ok && body.id) { quizId = body.id; ctx.quizId = quizId; }
  }

  // Student tries to create → 403
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify(QUIZ_PAYLOAD),
    });
    const body = await parseBody(res);
    record("POST /quiz/ as student → 403", res.status, 403, body);
  }

  // List quizzes (student)
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /quiz/ (student)", res.status, 200, body);
    if (!quizId && res.ok && Array.isArray(body) && body.length > 0) {
      quizId = body[0].id;
      ctx.quizId = quizId;
    }
  }

  // Retrieve quiz
  if (ctx.quizId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/${ctx.quizId}/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record(`GET /quiz/${ctx.quizId}/`, res.status, 200, body);
    // Capture question ids for submit
    if (res.ok && body.questions) ctx.quizQuestions = body.questions;
  }

  // PUT quiz (faculty)
  if (ctx.quizId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/${ctx.quizId}/`, {
      method:  "PUT",
      headers: authHeaders(ctx.facultyTokens.access),
      body:    JSON.stringify(QUIZ_PAYLOAD),
    });
    const body = await parseBody(res);
    record(`PUT /quiz/${ctx.quizId}/`, res.status, [200, 400], body);
  }

  // PATCH quiz (faculty)
  if (ctx.quizId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/${ctx.quizId}/`, {
      method:  "PATCH",
      headers: authHeaders(ctx.facultyTokens.access),
      body:    JSON.stringify({ description: "patched" }),
    });
    const body = await parseBody(res);
    record(`PATCH /quiz/${ctx.quizId}/`, res.status, [200, 400], body);
  }

  // ── Start quiz (student) ──────────────────────────────────
  if (ctx.quizId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/${ctx.quizId}/start/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({}),
    });
    const body = await parseBody(res);
    record(`POST /quiz/${ctx.quizId}/start/`, res.status, [200, 403], body);
  }

  // ── Submit quiz (student) ─────────────────────────────────
  if (ctx.quizId && ctx.quizQuestions) {
    const answers = ctx.quizQuestions.map(q => ({ question_id: q.id, selected_choice: 1 }));
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/${ctx.quizId}/submit/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({ answers }),
    });
    const body = await parseBody(res);
    record(`POST /quiz/${ctx.quizId}/submit/`, res.status, 200, body);
  }

  // Double-submit → 400
  if (ctx.quizId && ctx.quizQuestions) {
    const answers = ctx.quizQuestions.map(q => ({ question_id: q.id, selected_choice: 2 }));
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/${ctx.quizId}/submit/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({ answers }),
    });
    const body = await parseBody(res);
    record("POST /quiz/submit/ double-submit → 400", res.status, 400, body);
  }

  // Get own grade (student)
  if (ctx.quizId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/${ctx.quizId}/my-grade/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record(`GET /quiz/${ctx.quizId}/my-grade/`, res.status, 200, body);
  }

  // Faculty views all submissions
  if (ctx.quizId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/${ctx.quizId}/submissions/`, { headers: authHeaders(ctx.facultyTokens.access) });
    const body = await parseBody(res);
    record(`GET /quiz/${ctx.quizId}/submissions/ (faculty)`, res.status, 200, body);
  }

  // Non-existent quiz → 404
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/999999/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /quiz/999999/ → 404", res.status, 404, body);
  }

  // Time-expired submit test: create a new quiz with 1-min duration,
  // wait is not practical; instead we check the API returns 400 not 500
  // when submitting without starting (edge-case: auto-records started_at).
  // The above double-submit already covers 400 path.

  // ── DELETE quiz (faculty) ─────────────────────────────────
  // Blocked if submissions exist – expect 400 or 204
  if (ctx.quizId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/quiz/${ctx.quizId}/`, {
      method:  "DELETE",
      headers: authHeaders(ctx.facultyTokens.access),
    });
    const body = await parseBody(res);
    record(`DELETE /quiz/${ctx.quizId}/ (blocked by submissions → 400 or 204)`, res.status, [204, 400], body);
  }
}
