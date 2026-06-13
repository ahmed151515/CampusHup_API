const API_BASE =
  "https://campus-hup-api--ahmedarafa20044.replit.app";

document.addEventListener("DOMContentLoaded", () => {
  const session = getSession();

  if (!session || !session.loggedIn) {
    window.location.href = "/login.html";
    return;
  }

  const token = session.accessToken;
  const courseCode = getCourseCode();

  if (!courseCode) return;

  loadAssignments(courseCode, token);

  document
    .getElementById("uploadSheetBtn")
    ?.addEventListener("click", () => {
      window.location.href = `sheets.html?subject=${courseCode}`;
    });
});

/* ================= AUTH ================= */
function getSession() {
  return JSON.parse(sessionStorage.getItem("campusHubSession"));
}

function getCourseCode() {
  return new URLSearchParams(window.location.search).get("subject");
}

/* ================= TOAST ================= */
function showToast(msg, success = true) {
  const toast = document.getElementById("sheetUploadToast");
  if (!toast) return;

  toast.hidden = false;
  toast.textContent = msg;
  toast.style.background = success ? "#e6f4ea" : "#fce8e6";
  toast.style.color = success ? "#137333" : "#c5221f";

  setTimeout(() => {
    toast.hidden = true;
  }, 2500);
}

/* ================= LOAD ================= */
async function loadAssignments(courseCode, token) {
  try {
    const res = await fetch(
      `${API_BASE}/api/v1/${courseCode}/assignments/`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (!res.ok) throw new Error("Failed to load assignments");

    const data = await res.json();

    renderAssignments(data);
    showToast("Assignments loaded successfully");
  } catch (err) {
    console.error("LOAD ERROR:", err);
    showToast("Failed to load assignments", false);
  }
}

/* ================= RENDER ================= */
function renderAssignments(assignments) {
  const tbody = document.querySelector("tbody");
  if (!tbody) return;

  tbody.innerHTML = "";

  assignments.forEach((a, index) => {
    const row = document.createElement("tr");

    row.innerHTML = `
      <td>${index + 1}</td>

      <td>${a.title}</td>

      <td>
        ${
          a.file
            ? `<a href="${a.file}" target="_blank">Open File</a>`
            : "-"
        }
      </td>

      <td>${formatDate(a.created_at)}</td>

      <td>
        <div class="action-icons">

          <img 
            src="../../assets/images/eye.svg"
            title="View Assignment"
            style="cursor:pointer"
            onclick="viewAssignment(${a.id})"
          />

          <!-- 🔥 UPDATED -->
          <img 
            src="../../assets/images/upload-sheet-icon.svg"
            title="View Submissions"
            style="cursor:pointer"
            onclick="viewSubmissions(${a.id})"
          />

          <img 
            src="../../assets/images/delete_icon_184061 1.svg"
            title="Delete"
            style="cursor:pointer"
            onclick="deleteAssignment(${a.id})"
          />

        </div>
      </td>
    `;

    tbody.appendChild(row);
  });
}

/* ================= 🔥 VIEW SUBMISSIONS (NEW) ================= */
function viewSubmissions(assignmentId) {
  const courseCode = getCourseCode();

  // 👉 نفتح صفحة submissions الحقيقية
  window.location.href =
    `sheet-submissions.html?subject=${courseCode}&assignmentId=${assignmentId}`;
}

/* ================= DELETE ================= */
async function deleteAssignment(id) {
  const session = getSession();
  const token = session.accessToken;
  const courseCode = getCourseCode();

  if (!confirm("Delete this assignment?")) return;

  const res = await fetch(
    `${API_BASE}/api/v1/${courseCode}/assignments/${id}/`,
    {
      method: "DELETE",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  if (res.status === 204) {
    loadAssignments(courseCode, token);
    showToast("Deleted successfully");
  } else {
    showToast("Delete failed", false);
  }
}

/* ================= NAV ================= */
function viewAssignment(id) {
  const courseCode = getCourseCode();
  window.location.href =
    `assignments.html?subject=${courseCode}&id=${id}`;
}

/* ================= DATE ================= */
function formatDate(date) {
  if (!date) return "-";
  return new Date(date).toLocaleDateString();
}