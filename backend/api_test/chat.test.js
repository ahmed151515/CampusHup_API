// ============================================================
//  chat.test.js  –  /api/v1/chat/*  (groups + messages)
// ============================================================
import { BASE_URL, authHeaders, parseBody, record } from "./config.js";

export async function run(ctx) {
  console.log("\n===== CHAT =====");

  // GET /api/v1/chat/  –  list my groups
  for (const [role, tokens] of [["student", ctx.studentTokens], ["faculty", ctx.facultyTokens]]) {
    const res  = await fetch(`${BASE_URL}/api/v1/chat/`, { headers: authHeaders(tokens.access) });
    const body = await parseBody(res);
    record(`GET /chat/ as ${role}`, res.status, 200, body);
  }

  // Unauthenticated → 401
  {
    const res  = await fetch(`${BASE_URL}/api/v1/chat/`);
    const body = await parseBody(res);
    record("GET /chat/ unauthenticated → 401", res.status, 401, body);
  }

  // GET /api/v1/chat/{course_code}/messages/  (student is member)
  {
    const res  = await fetch(`${BASE_URL}/api/v1/chat/${ctx.courseCode}/messages/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record(`GET /chat/${ctx.courseCode}/messages/ (student)`, res.status, 200, body);
  }

  // Non-existent course → 404
  {
    const res  = await fetch(`${BASE_URL}/api/v1/chat/NONEXISTENT/messages/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /chat/NONEXISTENT/messages/ → 404", res.status, 404, body);
  }
}
