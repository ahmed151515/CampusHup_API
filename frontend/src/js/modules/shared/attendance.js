const API_BASE = "https://campus-hup-api--ahmedarafa20044.replit.app";

const session = JSON.parse(sessionStorage.getItem("campusHubSession") || "{}");
const token = session.accessToken;

const params = new URLSearchParams(window.location.search);
const courseCode = params.get("subject");

function headers() {
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`
  };
}

document.addEventListener("DOMContentLoaded", () => {
  if (!token) return alert("Please login again");
  if (!courseCode) return console.log("Missing subject");

  if (document.getElementById("attendanceBody")) initStudent();
  if (document.getElementById("tbody")) initDoctor();
});

async function initStudent() {
  loadStudent();

  const form = document.getElementById("attendanceForm");
  const input = document.getElementById("sessionCode");

  if (!form || !input) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const code = input.value.trim();
    if (!code) return alert("Enter code");

    const res = await fetch(`${API_BASE}/api/v1/${courseCode}/attendance/`, {
      method: "POST",
      headers: headers(),
      body: JSON.stringify({ code })
    });

    const data = await res.json();

    if (res.ok) {
      input.value = "";
      loadStudent();
    } else {
      alert(data.detail || "Failed");
    }
  });
}

async function loadStudent() {
  const tbody = document.getElementById("attendanceBody");

  const res = await fetch(`${API_BASE}/api/v1/${courseCode}/attendance/me/`, {
    headers: headers()
  });

  const data = await res.json();

  tbody.innerHTML = "";

  if (!data || data.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5">No attendance yet</td></tr>`;
    return;
  }

  data.forEach((i, index) => {
    tbody.innerHTML += `
      <tr>
        <td>${index + 1}</td>
        <td>${i.course_id}</td>
        <td>${i.date}</td>
        <td>${i.is_present ? "Present" : "Absent"}</td>
        
      </tr>
    `;
  });
}

async function initDoctor() {
  loadDoctor();

  const btn = document.getElementById("generateBtn");
  if (btn) btn.onclick = generateCode;
}

async function generateCode() {
  const codeBox = document.getElementById("codeBox");
  const timer = document.getElementById("timer");

  const res = await fetch(`${API_BASE}/api/v1/${courseCode}/attendance/code/`, {
    headers: headers()
  });

  const data = await res.json();

  codeBox.innerText = data.code;

  let t = data.expires_in;

  const interval = setInterval(() => {
    timer.innerText = t;
    t--;

    if (t < 0) {
      clearInterval(interval);
      timer.innerText = "expired";
    }
  }, 1000);
}

async function loadDoctor() {
  const tbody = document.getElementById("tbody");

  const res = await fetch(`${API_BASE}/api/v1/${courseCode}/attendance/`, {
    headers: headers()
  });

  const data = await res.json();

  tbody.innerHTML = "";

  data.forEach((i, index) => {
    tbody.innerHTML += `
      <tr>
        <td>${index + 1}</td>
        <td>${i.student_id}</td>
        <td>${i.is_present}</td>
        <td>${i.date}</td>
      </tr>
    `;
  });
}