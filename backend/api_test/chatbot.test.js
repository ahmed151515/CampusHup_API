// ============================================================
//  chatbot.test.js  –  /api/v1/chatbot/chat/
// ============================================================
import { BASE_URL, authHeaders, parseBody, record } from "./config.js";

export async function run(ctx) {
  console.log("\n===== CHATBOT / AI =====");

  // Happy path
  {
    const res  = await fetch(`${BASE_URL}/api/v1/chatbot/chat/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({ message: "What is the syllabus for this course?" }),
    });
    const body = await parseBody(res);
    record("POST /chatbot/chat/ (student)", res.status, 200, body);
  }

  // Empty message: API handles it gracefully and returns a 200 AI reply
  {
    const res  = await fetch(`${BASE_URL}/api/v1/chatbot/chat/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({ message: "" }),
    });
    const body = await parseBody(res);
    record("POST /chatbot/chat/ empty message → 200 (AI replies gracefully)", res.status, 200, body);
  }

  // 🐛 BUG: missing `message` field crashes the server with 500.
  // Expected: 400. This SHOULD fail until the backend adds a try/except.
  {
    const res  = await fetch(`${BASE_URL}/api/v1/chatbot/chat/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({}),
    });
    const body = await parseBody(res);
    record("POST /chatbot/chat/ missing message → 400 [BUG: currently 500]", res.status, 400, body);
  }

  // Unauthenticated – schema shows `{}` so it may allow anonymous; accept 200 or 401
  {
    const res  = await fetch(`${BASE_URL}/api/v1/chatbot/chat/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ message: "hello" }),
    });
    const body = await parseBody(res);
    record("POST /chatbot/chat/ unauthenticated → 200 or 401", res.status, [200, 401], body);
  }
}
