const API_BASE =
  "https://campus-hup-api--ahmedarafa20044.replit.app";

document.addEventListener("DOMContentLoaded", () => {
  const session = getSession();

  if (!session || !session.loggedIn) {
    window.location.href = "/login.html";
    return;
  }

  const token = session.accessToken;

  const courseCode = getParam("subject");
  const id = getParam("id");

  if (!courseCode) return;

  if (id) {
    loadSingleAssignment(courseCode, id, token);
  }

  document
    .querySelector("[data-back-to-list]")
    ?.addEventListener("click", () => {
      window.location.href = `sheet-list.html?subject=${courseCode}`;
    });
});

function getSession() {
  return JSON.parse(sessionStorage.getItem("campusHubSession"));
}

function getParam(key) {
  return new URLSearchParams(window.location.search).get(key);
}

async function loadSingleAssignment(courseCode, id, token) {
  try {
    const res = await fetch(
      `${API_BASE}/api/v1/${courseCode}/assignments/${id}/`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (!res.ok) throw new Error("Failed to load assignment");

    const data = await res.json();

    renderAssignment(data);
  } catch (err) {
    console.error("LOAD ERROR:", err);
  }
}

function renderAssignment(a) {
  const container = document.querySelector(".instructorInfo_content");
  const panel = document.getElementById("sheetViewPanel");

  if (panel) panel.hidden = false;

  if (!container) return;

  document.getElementById("sheetViewTitle").textContent = a.title;
  document.getElementById("sheetViewType").textContent = "Assignment";
  document.getElementById("sheetViewDate").textContent = formatDate(
    a.created_at
  );

  container.innerHTML = `
    

    ${
      a.file
        ? `
        <iframe
          src="https://docs.google.com/gview?url=${encodeURIComponent(
            a.file
          )}&embedded=true"
          width="100%"
          height="550px"
          style="border:none;border-radius:10px;"
        ></iframe>
      `
        : `<p>No file uploaded</p>`
    }
  `;
}

function formatDate(date) {
  return new Date(date).toLocaleDateString();
}