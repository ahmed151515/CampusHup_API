// ============================================================
//  teardown.js  –  clean up any resources created during the run
//
//  NOTE: We no longer delete the course because it is the seeded
//  prod course (cs101) shared by all users. Only ephemeral
//  resources (test users, test departments) were already cleaned
//  up inside their own test modules.
// ============================================================
import { record } from "./config.js";

export async function run(_ctx) {
  console.log("\n===== TEARDOWN =====");
  console.log("  ℹ️  Using seeded course (cs101) — no course deletion needed.");
  record("Teardown: no-op (seeded course preserved)", 204, 204, null);
}
