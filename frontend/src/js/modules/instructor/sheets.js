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

  const saveBtn = document.querySelector("[data-save-sheet]");

  saveBtn?.addEventListener("click", () => {
    createAssignment(courseCode, token, saveBtn);
  });
});

async function createAssignment(courseCode, token, btn) {
  const title = document.getElementById("sheetTitle")?.value.trim();
  const description =
    document.querySelector(".instructorInfo_content")?.innerText || "";
  const file = document.getElementById("sheetPdfInput")?.files[0];

  if (!title) {
    alert("Title is required");
    return;
  }

  btn.disabled = true;
  btn.innerText = "Uploading...";

  const formData = new FormData();
  formData.append("title", title);
  formData.append("description", description);
  formData.append("due_date", new Date().toISOString());
  formData.append("max_grade", 100);

  if (file) {
    formData.append("file", file);
  }

  try {
    const res = await fetch(
      `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${courseCode}/assignments/`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      }
    );

    if (!res.ok) {
      const err = await res.text();
      throw new Error(err);
    }

    alert("Assignment created successfully");

    window.location.href =
      `sheet-list.html?subject=${courseCode}`;
  } catch (err) {
    console.error("CREATE ERROR:", err);
    alert("Failed to create assignment");
  } finally {
    btn.disabled = false;
    btn.innerText = "Save / Upload Sheet";
  }
}


function getSession() {
  return JSON.parse(sessionStorage.getItem("campusHubSession"));
}

function getCourseCode() {
  const params = new URLSearchParams(window.location.search);
  return params.get("course_code") || params.get("subject");
}
