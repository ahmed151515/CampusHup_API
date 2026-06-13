const API_BASE =
  "https://campus-hup-api--ahmedarafa20044.replit.app/api/v1";

document.addEventListener("DOMContentLoaded", () => {
  const session = getSession();

  if (!session || !session.loggedIn) {
    window.location.href = "/login.html";
    return;
  }

  const token = session.accessToken;
  const courseCode = getCourseCode();

  if (!courseCode) {
    console.error("Missing course code");
    return;
  }

  loadAllSubmissions(courseCode, token);
});

function getSession() {
  return JSON.parse(sessionStorage.getItem("campusHubSession"));
}

function getCourseCode() {
  return new URLSearchParams(window.location.search).get("subject");
}

async function fetchSubmissions(courseCode, token) {
  try {
    const res = await fetch(
      `${API_BASE}/${courseCode}/assignments/`,
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (!res.ok) throw new Error("Failed to load assignments");

    const assignments = await res.json();

    let allSubmissions = [];

    for (const a of assignments) {
      const subRes = await fetch(
        `${API_BASE}/${courseCode}/assignments/${a.id}/submissions/`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!subRes.ok) continue;

      const subs = await subRes.json();

      subs.forEach((s) => {
        allSubmissions.push({
          ...s,
          assignment_title: a.title,
        });
      });
    }

    return allSubmissions;
  } catch (err) {
    console.error(err);
    return [];
  }
}

async function loadAllSubmissions(courseCode, token) {
  const data = await fetchSubmissions(courseCode, token);
  renderTable(data);
}

function renderTable(data) {
  const tbody = document.querySelector("tbody");

  if (!tbody) return;

  tbody.innerHTML = "";

  if (!data.length) {
    tbody.innerHTML = `
      <tr>
        <td colspan="6">No submissions found</td>
      </tr>
    `;
    return;
  }

  data.forEach((s, index) => {
    const row = document.createElement("tr");

    row.innerHTML = `
      <td>${index + 1}</td>

      <td>${s.student || "-"}</td>

      <td>${s.assignment_title || "-"}</td>

      <td>
        ${
          s.file
            ? `<a href="${s.file}" target="_blank">Open File</a>`
            : "-"
        }
      </td>

      <td>${s.status || "pending"}</td>

      <td>${s.grade ?? "-"}</td>

      <td>${formatDate(s.submitted_at)}</td>
    `;

    tbody.appendChild(row);
  });
}


function formatDate(date) {
  if (!date) return "-";
  return new Date(date).toLocaleString();
}