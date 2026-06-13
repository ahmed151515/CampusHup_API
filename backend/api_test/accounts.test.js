// ============================================================
//  accounts.test.js  –  /api/v1/accounts/*  (students, faculty, me, departments)
// ============================================================
import { BASE_URL, authHeaders, parseBody, record } from "./config.js";

const TS = Date.now(); // unique suffix to avoid collisions

export async function run(ctx) {
  console.log("\n===== ACCOUNTS – ME =====");

  // GET /api/v1/accounts/me/ – each role
  for (const [role, tokens] of [["admin", ctx.adminTokens], ["faculty", ctx.facultyTokens], ["student", ctx.studentTokens]]) {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/me/`, { headers: authHeaders(tokens.access) });
    const body = await parseBody(res);
    record(`GET /me/ as ${role}`, res.status, 200, body);
  }

  // Unauthenticated
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/me/`);
    const body = await parseBody(res);
    record("GET /me/ unauthenticated → 401", res.status, 401, body);
  }

  // ── Departments ────────────────────────────────────────────
  console.log("\n===== ACCOUNTS – DEPARTMENTS =====");

  let deptCode = null;

  // List departments
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/departments/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record("GET /departments/ (admin)", res.status, 200, body);
    if (res.ok && Array.isArray(body) && body.length > 0) {
      deptCode = body[0].code;
      ctx.existingDeptCode = deptCode; // reuse for course creation
    }
  }

  // Create department
  const newDeptCode = `TD${TS}`.slice(0, 20);
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/departments/`, {
      method:  "POST",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({ name: `Test Dept ${TS}`, code: newDeptCode, description: "integration test dept" }),
    });
    const body = await parseBody(res);
    record("POST /departments/ (admin)", res.status, 201, body);
    if (res.ok) ctx.testDeptCode = newDeptCode;
  }

  // Student tries to create department → 403
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/departments/`, {
      method:  "POST",
      headers: authHeaders(ctx.studentTokens.access),
      body:    JSON.stringify({ name: "Hacked Dept", code: "HACK", description: "" }),
    });
    const body = await parseBody(res);
    record("POST /departments/ as student → 403", res.status, 403, body);
  }

  // Retrieve, PATCH, DELETE the created department
  const useDept = ctx.testDeptCode || newDeptCode;
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/departments/${useDept}/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record(`GET /departments/${useDept}/`, res.status, 200, body);
  }
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/departments/${useDept}/`, {
      method:  "PUT",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({ name: `Test Dept ${TS} PUT`, code: useDept, description: "put patched" }),
    });
    const body = await parseBody(res);
    record(`PUT /departments/${useDept}/`, res.status, 200, body);
  }
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/departments/${useDept}/`, {
      method:  "PATCH",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({ description: "patched" }),
    });
    const body = await parseBody(res);
    record(`PATCH /departments/${useDept}/`, res.status, 200, body);
  }
  // Non-existent department → 404
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/departments/NONEXIST/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record("GET /departments/NONEXIST/ → 404", res.status, 404, body);
  }
  // DELETE test department
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/departments/${useDept}/`, {
      method:  "DELETE",
      headers: authHeaders(ctx.adminTokens.access),
    });
    record(`DELETE /departments/${useDept}/`, res.status, 204, null);
  }

  // ── Students ───────────────────────────────────────────────
  console.log("\n===== ACCOUNTS – STUDENTS =====");

  const newStudentId = `S${TS}`.slice(0, 30);
  const deptForAccounts = ctx.existingDeptCode || "03"; // seed CS dept code

  // List
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/students/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record("GET /students/ (admin)", res.status, 200, body);
  }

  // Create
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/students/`, {
      method:  "POST",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({
        college_id:      newStudentId,
        first_name:      "Test",
        last_name:       "Student",
        email:           `s${TS}@test.com`,
        department:      deptForAccounts,
        student_profile: { join_date_year: 2024 },
      }),
    });
    const body = await parseBody(res);
    record("POST /students/ (admin)", res.status, 201, body);
    if (res.ok) ctx.testStudentId = newStudentId;
  }

  // Student tries to list students → 403
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/students/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /students/ as student → 403", res.status, 403, body);
  }

  // Retrieve, PATCH, DELETE created student
  const sid = ctx.testStudentId || newStudentId;
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/students/${sid}/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record(`GET /students/${sid}/`, res.status, 200, body);
  }
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/students/${sid}/`, {
      method:  "PUT",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({
        college_id:      sid,
        first_name:      "Test PUT",
        last_name:       "Student",
        email:           `s${TS}@test.com`,
        department:      deptForAccounts,
        student_profile: { join_date_year: 2024 },
      }),
    });
    const body = await parseBody(res);
    record(`PUT /students/${sid}/`, res.status, 200, body);
  }
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/students/${sid}/`, {
      method:  "PATCH",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({ first_name: "Patched" }),
    });
    const body = await parseBody(res);
    record(`PATCH /students/${sid}/`, res.status, 200, body);
  }
  // Non-existent → 404
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/students/NOSUCHSTUDENT/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record("GET /students/NOSUCHSTUDENT/ → 404", res.status, 404, body);
  }
  // DELETE (soft)
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/students/${sid}/`, {
      method:  "DELETE",
      headers: authHeaders(ctx.adminTokens.access),
    });
    record(`DELETE /students/${sid}/`, res.status, 204, null);
  }

  // ── Faculty ────────────────────────────────────────────────
  console.log("\n===== ACCOUNTS – FACULTY =====");

  const newFacultyId = `F${TS}`.slice(0, 30);

  // List
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/faculty/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record("GET /faculty/ (admin)", res.status, 200, body);
  }

  // Create
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/faculty/`, {
      method:  "POST",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({
        college_id: newFacultyId,
        first_name: "Test",
        last_name:  "Faculty",
        email:      `f${TS}@test.com`,
        department: deptForAccounts,
      }),
    });
    const body = await parseBody(res);
    record("POST /faculty/ (admin)", res.status, 201, body);
    if (res.ok) ctx.testFacultyId = newFacultyId;
  }

  // Student tries → 403
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/faculty/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /faculty/ as student → 403", res.status, 403, body);
  }

  const fid = ctx.testFacultyId || newFacultyId;
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/faculty/${fid}/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record(`GET /faculty/${fid}/`, res.status, 200, body);
  }
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/faculty/${fid}/`, {
      method:  "PUT",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({
        college_id: fid,
        first_name: "Test PUT",
        last_name:  "Faculty",
        email:      `f${TS}@test.com`,
        department: deptForAccounts,
      }),
    });
    const body = await parseBody(res);
    record(`PUT /faculty/${fid}/`, res.status, 200, body);
  }
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/faculty/${fid}/`, {
      method:  "PATCH",
      headers: authHeaders(ctx.adminTokens.access),
      body:    JSON.stringify({ first_name: "Patched" }),
    });
    const body = await parseBody(res);
    record(`PATCH /faculty/${fid}/`, res.status, 200, body);
  }
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/faculty/NOSUCHFACULTY/`, { headers: authHeaders(ctx.adminTokens.access) });
    const body = await parseBody(res);
    record("GET /faculty/NOSUCHFACULTY/ → 404", res.status, 404, body);
  }
  {
    const res  = await fetch(`${BASE_URL}/api/v1/accounts/faculty/${fid}/`, {
      method:  "DELETE",
      headers: authHeaders(ctx.adminTokens.access),
    });
    record(`DELETE /faculty/${fid}/`, res.status, 204, null);
  }
}
