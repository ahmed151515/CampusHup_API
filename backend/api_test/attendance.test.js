// ============================================================
//  attendance.test.js  –  /api/v1/{course_code}/attendance/*
// ============================================================
import { BASE_URL, authHeaders, parseBody, record } from "./config.js";

export async function run(ctx) {
  console.log("\n===== ATTENDANCE =====");
  const cc = ctx.courseCode;

  // Faculty gets attendance code
  let attendanceCode = null;
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/code/`, { headers: authHeaders(ctx.facultyTokens.access) });
    const body = await parseBody(res);
    record("GET /attendance/code/ (faculty)", res.status, 200, body);
    if (res.ok && body.code) attendanceCode = body.code;
  }

  // Student tries to get code → 403, not 500
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/code/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /attendance/code/ as student → 403", res.status, 403, body);
  }

  // Student marks attendance — accepts 201 (new) OR 400 already_marked (already ran today on prod)
  let attendanceId = null;
  if (attendanceCode) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({ code: attendanceCode }),
    });
    const body = await parseBody(res);
    record("POST /attendance/ student with valid code", res.status, [201, 400], body);
    if (res.ok && body.id) { attendanceId = body.id; ctx.attendanceId = attendanceId; }
  }

  // Duplicate attendance mark → 400 already_marked
  if (attendanceCode) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({ code: attendanceCode }),
    });
    const body = await parseBody(res);
    record("POST /attendance/ duplicate → 400 already_marked", res.status, 400, body);
  }

  // Expired / wrong code → 400 failed
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({ code: "BADCOD" }),
    });
    const body = await parseBody(res);
    record("POST /attendance/ bad code → 400 failed", res.status, 400, body);
  }

  // Unauthenticated → 401
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ code: "ABCDEF" }),
    });
    const body = await parseBody(res);
    record("POST /attendance/ unauthenticated → 401", res.status, 401, body);
  }

  // Faculty lists all attendance records
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/`, { headers: authHeaders(ctx.facultyTokens.access) });
    const body = await parseBody(res);
    record("GET /attendance/ (faculty)", res.status, 200, body);
    // grab first id if we don't have one
    if (!attendanceId && res.ok && Array.isArray(body) && body.length > 0) {
      attendanceId = body[0].id;
      ctx.attendanceId = attendanceId;
    }
  }

  // Student views own attendance
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/me/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /attendance/me/ (student)", res.status, 200, body);
  }

  // Faculty overrides attendance record
  if (ctx.attendanceId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/${ctx.attendanceId}/`, {
      method:  "PATCH",
      headers: authHeaders(ctx.facultyTokens.access),
      body:    JSON.stringify({ is_present: false }),
    });
    const body = await parseBody(res);
    record(`PATCH /attendance/${ctx.attendanceId}/ (faculty override)`, res.status, 200, body);
  }

  // Student tries to override → 403
  if (ctx.attendanceId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/${ctx.attendanceId}/`, {
      method:  "PATCH",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({ is_present: true }),
    });
    const body = await parseBody(res);
    record("PATCH /attendance/{id}/ as student → 403", res.status, 403, body);
  }

  // Non-existent attendance record → 404
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/attendance/999999/`, {
      method:  "PATCH",
      headers: authHeaders(ctx.facultyTokens.access),
      body:    JSON.stringify({ is_present: true }),
    });
    const body = await parseBody(res);
    record("PATCH /attendance/999999/ → 404", res.status, 404, body);
  }
}
