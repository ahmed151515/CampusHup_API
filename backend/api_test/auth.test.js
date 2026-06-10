// ============================================================
//  auth.test.js  –  /api/v1/auth/*  endpoints
// ============================================================
import { BASE_URL, PERSONAS, login, authHeaders, parseBody, record } from "./config.js";

export async function run(ctx) {
  console.log("\n===== AUTH =====");

  // ── Happy Path ───────────────────────────────────────────

  // Login – admin
  {
    const res  = await fetch(`${BASE_URL}/api/v1/auth/login/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ college_id: PERSONAS.admin.college_id, password: PERSONAS.admin.password }),
    });
    const body = await parseBody(res);
    record("Login admin", res.status, 200, body);
    if (res.ok) { ctx.adminTokens = body; }
  }

  // Login – faculty
  {
    const res  = await fetch(`${BASE_URL}/api/v1/auth/login/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ college_id: PERSONAS.faculty.college_id, password: PERSONAS.faculty.password }),
    });
    const body = await parseBody(res);
    record("Login faculty", res.status, 200, body);
    if (res.ok) { ctx.facultyTokens = body; }
  }

  // Login – student
  {
    const res  = await fetch(`${BASE_URL}/api/v1/auth/login/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ college_id: PERSONAS.student.college_id, password: PERSONAS.student.password }),
    });
    const body = await parseBody(res);
    record("Login student", res.status, 200, body);
    if (res.ok) { ctx.studentTokens = body; }
  }

  // Token refresh
  if (ctx.studentTokens?.refresh) {
    const res  = await fetch(`${BASE_URL}/api/v1/auth/token/refresh/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ refresh: ctx.studentTokens.refresh }),
    });
    const body = await parseBody(res);
    record("Token refresh", res.status, 200, body);
  }

  // ── Edge Cases ───────────────────────────────────────────

  // Wrong password → 401, not 500
  {
    const res  = await fetch(`${BASE_URL}/api/v1/auth/login/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ college_id: PERSONAS.admin.college_id, password: "WRONG_PASS" }),
    });
    const body = await parseBody(res);
    record("Login wrong password → 401", res.status, 401, body);
  }

  // Missing college_id field → 400
  {
    const res  = await fetch(`${BASE_URL}/api/v1/auth/login/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ password: "something" }),
    });
    const body = await parseBody(res);
    record("Login missing college_id → 400", res.status, 400, body);
  }

  // Invalid JWT → 401
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/me/`, {
      headers: { Authorization: "Bearer bad.token.here", "Content-Type": "application/json" },
    });
    const body = await parseBody(res);
    record("Invalid JWT on /me/ → 401", res.status, 401, body);
  }

  // Blacklist a disposable token, then verify it is rejected
  {
    // Login separately to get a token we can blacklist without breaking ctx
    const loginRes = await fetch(`${BASE_URL}/api/v1/auth/login/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ college_id: PERSONAS.student.college_id, password: PERSONAS.student.password }),
    });
    if (loginRes.ok) {
      const { access, refresh } = await loginRes.json();

      // Blacklist the refresh token
      const blRes  = await fetch(`${BASE_URL}/api/v1/auth/logout/`, {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    JSON.stringify({ refresh }),
      });
      const blBody = await parseBody(blRes);
      record("Logout (blacklist refresh token)", blRes.status, [200, 205], blBody);

      // Attempt to use the blacklisted refresh token again
      const reRes  = await fetch(`${BASE_URL}/api/v1/auth/token/refresh/`, {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    JSON.stringify({ refresh }),
      });
      const reBody = await parseBody(reRes);
      record("Blacklisted refresh token rejected → 401", reRes.status, 401, reBody);
    }
  }
}
