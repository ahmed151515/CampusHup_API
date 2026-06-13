// ============================================================
//  assignments.test.js  –  /api/v1/{course_code}/assignments/*
//                           and .../submissions/*
// ============================================================
import { BASE_URL, authHeaders, multipartAuthHeaders, parseBody, record } from "./config.js";

const FUTURE_DATE = new Date(Date.now() + 7 * 24 * 3600 * 1000).toISOString();

function pdfBlob() {
  const pdf = `%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n3 0 obj<</Type/Page/MediaBox[0 0 3 3]>>endobj\nxref\n0 4\n0000000000 65535 f\n0000000009 00000 n\n0000000058 00000 n\n0000000115 00000 n\ntrailer<</Size 4/Root 1 0 R>>\nstartxref\n190\n%%EOF`;
  return new Blob([pdf], { type: "application/pdf" });
}

export async function run(ctx) {
  console.log("\n===== ASSIGNMENTS =====");
  const cc = ctx.courseCode;

  // ── Create assignment (faculty) ───────────────────────────
  let assignmentId = null;
  {
    const form = new FormData();
    form.append("title",       "Test Assignment");
    form.append("description", "Integration test assignment");
    form.append("due_date",    FUTURE_DATE);
    form.append("max_grade",   "100");

    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/`, {
      method:  "POST",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("POST /assignments/ (faculty)", res.status, 201, body);
    if (res.ok && body.id) { assignmentId = body.id; ctx.assignmentId = assignmentId; }
  }

  // Student tries to create → 403
  {
    const form = new FormData();
    form.append("title",       "Hacked");
    form.append("description", "x");
    form.append("due_date",    FUTURE_DATE);
    form.append("max_grade",   "50");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/`, {
      method:  "POST",
      headers: multipartAuthHeaders(ctx.studentTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("POST /assignments/ as student → 403", res.status, 403, body);
  }

  // Missing required field → 400
  {
    const form = new FormData();
    form.append("title", "Missing fields");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/`, {
      method:  "POST",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("POST /assignments/ missing fields → 400", res.status, 400, body);
  }

  // List assignments (student)
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /assignments/ (student)", res.status, 200, body);
    if (!assignmentId && res.ok && Array.isArray(body) && body.length > 0) {
      assignmentId = body[0].id;
      ctx.assignmentId = assignmentId;
    }
  }

  // Retrieve single
  if (ctx.assignmentId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record(`GET /assignments/${ctx.assignmentId}/`, res.status, 200, body);
  }

  // Non-existent → 404
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/999999/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /assignments/999999/ → 404", res.status, 404, body);
  }

  // PUT (faculty)
  if (ctx.assignmentId) {
    const form = new FormData();
    form.append("title",       "PUT Title");
    form.append("description", "PUT by test");
    form.append("due_date",    FUTURE_DATE);
    form.append("max_grade",   "95");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/`, {
      method:  "PUT",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record(`PUT /assignments/${ctx.assignmentId}/`, res.status, 200, body);
  }

  // PATCH (faculty)
  if (ctx.assignmentId) {
    const form = new FormData();
    form.append("title",       "Updated Title");
    form.append("description", "Updated by test");
    form.append("due_date",    FUTURE_DATE);
    form.append("max_grade",   "90");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/`, {
      method:  "PATCH",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record(`PATCH /assignments/${ctx.assignmentId}/`, res.status, 200, body);
  }

  // ── Submissions ───────────────────────────────────────────
  console.log("\n===== SUBMISSIONS =====");

  let submissionId = null;
  if (ctx.assignmentId) {
    // Student submits
    const form = new FormData();
    form.append("file", pdfBlob(), "submission.pdf");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/submissions/`, {
      method:  "POST",
      headers: multipartAuthHeaders(ctx.studentTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("POST /submissions/ (student)", res.status, 201, body);
    if (res.ok && body.id) { submissionId = body.id; ctx.submissionId = submissionId; }
  }

  // 🐛 BUG: duplicate submission crashes with 500 instead of returning 400.
  // Expected: 400 ("already submitted"). Stays ❌ until backend adds try/except.
  if (ctx.assignmentId) {
    const form = new FormData();
    form.append("file", pdfBlob(), "submission2.pdf");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/submissions/`, {
      method:  "POST",
      headers: multipartAuthHeaders(ctx.studentTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("POST /submissions/ duplicate → 400 [BUG: currently 500]", res.status, 400, body);
  }

  // Faculty lists submissions
  if (ctx.assignmentId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/submissions/`, { headers: authHeaders(ctx.facultyTokens.access) });
    const body = await parseBody(res);
    record("GET /submissions/ (faculty)", res.status, 200, body);
    if (!submissionId && res.ok && Array.isArray(body) && body.length > 0) {
      submissionId = body[0].id;
      ctx.submissionId = submissionId;
    }
  }

  // Retrieve single submission
  if (ctx.assignmentId && ctx.submissionId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/submissions/${ctx.submissionId}/`, { headers: authHeaders(ctx.facultyTokens.access) });
    const body = await parseBody(res);
    record(`GET /submissions/${ctx.submissionId}/`, res.status, 200, body);
  }

  // Grade submission (valid)
  if (ctx.assignmentId && ctx.submissionId) {
    const form = new FormData();
    form.append("grade",    "85");
    form.append("feedback", "Good work");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/submissions/${ctx.submissionId}/grade/`, {
      method:  "PATCH",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("PATCH /submissions/{id}/grade/ (faculty)", res.status, 200, body);
  }

  // Grade exceeds max_grade → 400
  if (ctx.assignmentId && ctx.submissionId) {
    const form = new FormData();
    form.append("grade", "999");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/submissions/${ctx.submissionId}/grade/`, {
      method:  "PATCH",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("PATCH /grade/ grade > max_grade → 400", res.status, 400, body);
  }

  // Student tries to grade → 403
  if (ctx.assignmentId && ctx.submissionId) {
    const form = new FormData();
    form.append("grade", "50");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/submissions/${ctx.submissionId}/grade/`, {
      method:  "PATCH",
      headers: multipartAuthHeaders(ctx.studentTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("PATCH /grade/ as student → 403", res.status, 403, body);
  }

  // ── Cleanup: delete assignment (cascades submissions) ─────
  if (ctx.assignmentId) {
    const res = await fetch(`${BASE_URL}/api/v1/${cc}/assignments/${ctx.assignmentId}/`, {
      method:  "DELETE",
      headers: authHeaders(ctx.facultyTokens.access),
    });
    record(`DELETE /assignments/${ctx.assignmentId}/`, res.status, 204, null);
  }
}
