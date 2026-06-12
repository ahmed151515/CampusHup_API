// ============================================================
//  contents.test.js  –  /api/v1/{course_code}/contents/*
// ============================================================
import { BASE_URL, authHeaders, multipartAuthHeaders, parseBody, record } from "./config.js";

// Minimal valid single-page PDF bytes (hand-crafted)
function minimalPdfBuffer() {
  const pdf = `%PDF-1.4
1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj
2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj
3 0 obj<</Type/Page/MediaBox[0 0 3 3]>>endobj
xref
0 4
0000000000 65535 f
0000000009 00000 n
0000000058 00000 n
0000000115 00000 n
trailer<</Size 4/Root 1 0 R>>
startxref
190
%%EOF`;
  return Buffer.from(pdf);
}

export async function run(ctx) {
  console.log("\n===== CONTENTS =====");
  const cc = ctx.courseCode;

  // ── Happy path: faculty uploads a PDF ─────────────────────
  let contentId = null;
  {
    const form = new FormData();
    form.append("title", "Integration Test Material");
    form.append("file", new Blob([minimalPdfBuffer()], { type: "application/pdf" }), "test.pdf");

    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/`, {
      method:  "POST",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("POST /contents/ (faculty, valid PDF)", res.status, 201, body);
    if (res.ok && body.id) { contentId = body.id; ctx.contentId = contentId; }
  }

  // Student uploads → 403
  {
    const form = new FormData();
    form.append("title", "Hacked Material");
    form.append("file", new Blob([minimalPdfBuffer()], { type: "application/pdf" }), "test.pdf");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/`, {
      method:  "POST",
      headers: multipartAuthHeaders(ctx.studentTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("POST /contents/ as student → 403", res.status, 403, body);
  }

  // Non-PDF file (.txt) → 400, not 500
  {
    const form = new FormData();
    form.append("title", "Bad File");
    form.append("file", new Blob(["hello world"], { type: "text/plain" }), "bad.txt");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/`, {
      method:  "POST",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("POST /contents/ with .txt → 400", res.status, 400, body);
  }

  // Oversized file (>10 MB blob) → 400, not 500
  {
    const bigBuf = Buffer.alloc(11 * 1024 * 1024, 0x20); // 11 MB of spaces
    const form   = new FormData();
    form.append("title", "Oversized");
    form.append("file", new Blob([bigBuf], { type: "application/pdf" }), "big.pdf");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/`, {
      method:  "POST",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record("POST /contents/ oversized (>10MB) → 400", res.status, 400, body);
  }

  // List contents (student)
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /contents/ (student)", res.status, 200, body);
    if (!contentId && res.ok && Array.isArray(body) && body.length > 0) {
      contentId = body[0].id;
      ctx.contentId = contentId;
    }
  }

  // Retrieve single
  if (ctx.contentId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/${ctx.contentId}/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record(`GET /contents/${ctx.contentId}/`, res.status, 200, body);
  }

  // Non-existent → 404
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/999999/`, { headers: authHeaders(ctx.studentTokens.access) });
    const body = await parseBody(res);
    record("GET /contents/999999/ → 404", res.status, 404, body);
  }

  // PUT title (faculty)
  if (ctx.contentId) {
    const form = new FormData();
    form.append("title", "PUT Title");
    form.append("file", new Blob([minimalPdfBuffer()], { type: "application/pdf" }), "test.pdf");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/${ctx.contentId}/`, {
      method:  "PUT",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record(`PUT /contents/${ctx.contentId}/`, res.status, 200, body);
  }

  // PATCH title (faculty)
  if (ctx.contentId) {
    const form = new FormData();
    form.append("title", "Patched Title");
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/${ctx.contentId}/`, {
      method:  "PATCH",
      headers: multipartAuthHeaders(ctx.facultyTokens.access),
      body:    form,
    });
    const body = await parseBody(res);
    record(`PATCH /contents/${ctx.contentId}/`, res.status, 200, body);
  }

  // DELETE (faculty)
  if (ctx.contentId) {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/${ctx.contentId}/`, {
      method:  "DELETE",
      headers: authHeaders(ctx.facultyTokens.access),
    });
    record(`DELETE /contents/${ctx.contentId}/`, res.status, 204, null);
  }

  // Unauthenticated → 401
  {
    const res  = await fetch(`${BASE_URL}/api/v1/${cc}/contents/`);
    const body = await parseBody(res);
    record("GET /contents/ unauthenticated → 401", res.status, 401, body);
  }
}
