// ============================================================
//  courses.test.js  –  /api/v1/courses/*
//  Sets up ctx.courseCode used by all downstream tests.
// ============================================================
import { BASE_URL, COURSE_CODE, PERSONAS, authHeaders, parseBody, record } from "./config.js";

export async function run(ctx) {
  console.log("\n===== COURSES =====");

  const dept = ctx.existingDeptCode || "03"; // seed dept code for CS

  // ── Create course (required by downstream tests) ──────────
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/`, {
      method:  "POST",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({
        course_code:  COURSE_CODE,
        course_name:  "Integration Test Course",
        description:  "Auto-created by integration test suite",
        credit_hours: 3,
        department:   dept,
        semester:     1,
      }),
    });
    const body = await parseBody(res);
    record("POST /courses/ (admin – 400 if cs101 already seeded)", res.status, [200, 201, 400], body);
    if (res.ok) ctx.courseCode = COURSE_CODE;
  }

  // If course already existed (400 conflict), still set ctx.courseCode
  if (!ctx.courseCode) ctx.courseCode = COURSE_CODE;

  // List courses
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record("GET /courses/ (admin)", res.status, 200, body);
  }

  // Retrieve
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/${ctx.courseCode}/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record(`GET /courses/${ctx.courseCode}/`, res.status, 200, body);
  }

  // Non-existent course → 404, not 500
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/NONEXISTENT/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record("GET /courses/NONEXISTENT/ → 404", res.status, 404, body);
  }

  // PUT
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/${ctx.courseCode}/`, {
      method:  "PUT",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({
        course_code:  ctx.courseCode,
        course_name:  "Integration Test Course PUT",
        description:  "PUT by integration test suite",
        credit_hours: 3,
        department:   dept,
        semester:     1,
      }),
    });
    const body = await parseBody(res);
    record(`PUT /courses/${ctx.courseCode}/`, res.status, 200, body);
  }

  // PATCH
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/${ctx.courseCode}/`, {
      method:  "PATCH",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({ description: "patched by integration test" }),
    });
    const body = await parseBody(res);
    record(`PATCH /courses/${ctx.courseCode}/`, res.status, 200, body);
  }

  // Students CAN list courses on this API (returns 200)
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /courses/ as student → 200 (students can list)", res.status, 200, body);
  }

  // Unauthenticated → 401
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/`);
    const body = await parseBody(res);
    record("GET /courses/ unauthenticated → 401", res.status, 401, body);
  }

  // ── Assign faculty to course ──────────────────────────────
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/${ctx.courseCode}/assign-faculty/`, {
      method:  "POST",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({ faculty: PERSONAS.faculty.college_id, role: "lecturer" }),
    });
    const body = await parseBody(res);
    record(`POST /courses/${ctx.courseCode}/assign-faculty/`, res.status, [200, 201, 400], body);
  }

  // List faculty on course
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/${ctx.courseCode}/faculty/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record(`GET /courses/${ctx.courseCode}/faculty/`, res.status, 200, body);
  }

  // Duplicate faculty assignment → 400
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/${ctx.courseCode}/assign-faculty/`, {
      method:  "POST",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({ faculty: PERSONAS.faculty.college_id, role: "lecturer" }),
    });
    const body = await parseBody(res);
    record(`POST assign-faculty duplicate → 400`, res.status, 400, body);
  }

  // ── Enroll student ────────────────────────────────────────
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/${ctx.courseCode}/enroll/`, {
      method:  "POST",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({ student: PERSONAS.student.college_id }),
    });
    const body = await parseBody(res);
    record(`POST /courses/${ctx.courseCode}/enroll/`, res.status, [200, 201, 400], body);
  }

  // List enrollments
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/${ctx.courseCode}/enrollments/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record(`GET /courses/${ctx.courseCode}/enrollments/`, res.status, 200, body);
  }

  // Duplicate enrollment → 400
  {
    const res  = await fetch(`${BASE_URL}/api/v1/courses/${ctx.courseCode}/enroll/`, {
      method:  "POST",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({ student: PERSONAS.student.college_id }),
    });
    const body = await parseBody(res);
    record("Duplicate enroll → 400", res.status, 400, body);
  }

  // DELETE test on a temporary course (to avoid deleting the seeded one)
  {
    const tempCourseCode = `TMP${Date.now()}`.slice(0, 10);
    // Create
    await fetch(`${BASE_URL}/api/v1/courses/`, {
      method:  "POST",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({
        course_code:  tempCourseCode,
        course_name:  "Temp Course",
        description:  "To be deleted",
        credit_hours: 3,
        department:   dept,
        semester:     1,
      }),
    });
    // Delete
    const res = await fetch(`${BASE_URL}/api/v1/courses/${tempCourseCode}/`, {
      method:  "DELETE",
      headers: authHeaders(ctx.adminTokens.access),
    });
    record(`DELETE /courses/${tempCourseCode}/ (temporary course)`, res.status, 204, null);
  }
}
