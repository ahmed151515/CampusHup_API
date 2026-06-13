// ============================================================
//  config.js  –  shared config, helpers, result tracking
// ============================================================

export const BASE_URL = "https://campus-hup-api--ahmedarafa20044.replit.app";

// Passwords equal the college_id for every test account
export const PERSONAS = {
  admin:   { college_id: "su",   password: "su"   },
  faculty: { college_id: "dr001",     password: "dr001"     },
  student: { college_id: "2022030001", password: "2022030001" },
};

// Seeded course on prod — courses.test.js will try to create it (no-op if it already exists)
export const COURSE_CODE = "cs101";

// ── helpers ──────────────────────────────────────────────────

export async function login(persona) {
  const res = await fetch(`${BASE_URL}/api/v1/auth/login/`, {
    method:  "POST",
    headers: { "Content-Type": "application/json" },
    body:    JSON.stringify({ college_id: persona.college_id, password: persona.password }),
  });
  if (!res.ok) throw new Error(`Login failed for ${persona.college_id}: ${res.status}`);
  return res.json(); // { access, refresh }
}

export function authHeaders(token) {
  return { Authorization: `Bearer ${token}`, "Content-Type": "application/json" };
}

export function multipartAuthHeaders(token) {
  return { Authorization: `Bearer ${token}` }; // let fetch set Content-Type for FormData
}

// Safe JSON parse – returns raw text on failure
export async function parseBody(res) {
  const text = await res.text();
  try { return JSON.parse(text); } catch { return text; }
}

// ── result store ─────────────────────────────────────────────

const results = [];

export function record(name, status, expected, body) {
  const passed = Array.isArray(expected)
    ? expected.includes(status)
    : status === expected;
  const is5xx  = status >= 500;
  results.push({ name, status, expected, passed: passed && !is5xx, is5xx, body });
  const icon = is5xx ? "💥" : passed ? "✅" : "❌";
  console.log(`  ${icon}  [${status}] ${name}`);
  if (is5xx || !passed) {
    const preview = typeof body === "string" ? body.slice(0, 300) : JSON.stringify(body).slice(0, 300);
    console.log(`        Body: ${preview}`);
  }
}

export function printReport() {
  const total  = results.length;
  const passed = results.filter(r => r.passed).length;
  const failed = results.filter(r => !r.passed).length;
  const hits5xx = results.filter(r => r.is5xx);

  console.log("\n========================================");
  console.log("  CampusHub Integration Test Results");
  console.log("========================================");
  console.log(`  Total:   ${total}`);
  console.log(`  Passed:  ${passed} ✅`);
  console.log(`  Failed:  ${failed} ❌`);

  const failures = results.filter(r => !r.passed);
  if (failures.length) {
    console.log("\nFAILURES:");
    for (const f of failures) {
      const preview = typeof f.body === "string" ? f.body.slice(0, 200) : JSON.stringify(f.body).slice(0, 200);
      console.log(`  - ${f.name}: expected ${JSON.stringify(f.expected)}, got ${f.status}`);
      console.log(`    Body: ${preview}`);
    }
  }

  if (hits5xx.length) {
    console.log("\n5XX HITS (potential bugs):");
    for (const f of hits5xx) {
      console.log(`  - ${f.name}: got ${f.status}`);
    }
  }
  console.log("========================================\n");
}
