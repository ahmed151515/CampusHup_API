const API_BASE =
  "https://campus-hup-api--ahmedarafa20044.replit.app/api/v1";

function getSession() {
  const data = sessionStorage.getItem("campusHubSession");
  return data ? JSON.parse(data) : null;
}

function getToken() {
  return getSession()?.accessToken || null;
}

function getCourseCode() {
  const params = new URLSearchParams(window.location.search);
  return params.get("subject") || params.get("course_code") || "CS1212";
}

async function fetchAssignments() {
  const token = getToken();
  const course = getCourseCode();

  if (!token) {
    console.error("No access token found");
    return [];
  }

  try {
    const res = await fetch(
      `${API_BASE}/${course}/assignments/`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
      }
    );

    if (!res.ok) {
      console.error("API Error:", res.status);
      return [];
    }

    return await res.json();
  } catch (err) {
    console.error("Fetch error:", err);
    return [];
  }
}

function renderAssignments(data) {
  const tbody = document.querySelector("tbody");

  if (!tbody) {
    console.error("tbody not found in HTML");
    return;
  }

  tbody.innerHTML = "";

  if (!data || data.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="5">No assignments found</td>
      </tr>
    `;
    return;
  }

  data.forEach((item, index) => {
    const row = document.createElement("tr");

    row.innerHTML = `
      <td>${index + 1}</td>
      <td>${item.title || "-"}</td>
      <td>${item.created_by || "-"}</td>
      <td>${formatDate(item.due_date)}</td>
      <td>
        <button onclick="openAssignment(${item.id})">View</button>
        <button class="submit-btn" onclick="openSubmit(${item.id})">
          Submit
        </button>
      </td>
    `;

    tbody.appendChild(row);
  });
}

function formatDate(date) {
  if (!date) return "-";
  return new Date(date).toLocaleDateString();
}

function openAssignment(id) {
  const course = getCourseCode();
  window.location.href = `sheets.html?course=${course}&id=${id}`;
}

function openSubmit(assignmentId) {
  const input = document.createElement("input");
  input.type = "file";
  input.accept = "application/pdf";

  input.onchange = async () => {
    const file = input.files[0];
    if (!file) return;

    await submitAssignment(assignmentId, file);
  };

  input.click();
}

async function submitAssignment(assignmentId, file) {
  const token = getToken();
  const course = getCourseCode();

  if (!token) {
    alert("No token found");
    return;
  }

  const formData = new FormData();
  formData.append("file", file);

  try {
    const res = await fetch(
      `${API_BASE}/${course}/assignments/${assignmentId}/submissions/`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      }
    );

   if (!res.ok) {
  const txt = await res.text();

  console.log("STATUS =", res.status);
  console.log("BODY =", txt);

  return [];
}

    alert("Submitted successfully 🎉");
  } catch (err) {
    console.error(err);
    alert("Network error");
  }
}

async function loadSheets() {
  const data = await fetchAssignments();
  renderAssignments(data);
}

document.addEventListener("DOMContentLoaded", loadSheets);