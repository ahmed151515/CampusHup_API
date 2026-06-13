document.addEventListener("DOMContentLoaded", () => {
  const saveBtn = document.getElementById("saveBtn");
  const cancelBtn = document.getElementById("btnCancel");
  const resetBtn = document.getElementById("btnReset");
  const courseForm = document.getElementById("courseForm");
  const editCourseCode = sessionStorage.getItem("editCourseCode");

  if (editCourseCode) {
    loadCourseForEdit(editCourseCode);
  }

  const saveSubject = async () => {
    const session = JSON.parse(
      sessionStorage.getItem("campusHubSession") ||
        localStorage.getItem("campusHubSession"),
    );

    if (!session || !session.accessToken) {
      alert("Please login first");
      return;
    }

    const payload = {
      course_name: document.getElementById("courseName")?.value.trim() || "",
      course_code: document.getElementById("courseCode")?.value.trim() || "",
      description: document.getElementById("description")?.value.trim() || "",
      credit_hours:
        parseInt(document.getElementById("creditHours")?.value) || 0,
      semester: parseInt(document.getElementById("semester")?.value) || 1,
      department: document.getElementById("department")?.value.trim(),
      is_active: document.getElementById("isActive")?.value === "true",
    };

    const url = editCourseCode
      ? `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/courses/${encodeURIComponent(editCourseCode)}/`
      : "https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/courses/";

    const method = editCourseCode ? "PUT" : "POST";

    try {
      const response = await fetch(url, {
        method: method,
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${session.accessToken}`,
        },
        body: JSON.stringify(payload),
      });

      if (response.ok) {
        CampusHub.showToast("Saved successfully!", "success");

        sessionStorage.removeItem("editCourseCode");

        setTimeout(() => {
          window.location.href = "subjects-list.html";
        }, 1000);
      } else {
        const result = await response.json();
        alert("Error: " + JSON.stringify(result));
      }
    } catch (error) {
      alert("Connection error");
    }
  };

  async function loadCourseForEdit(code) {
    const session = JSON.parse(
      sessionStorage.getItem("campusHubSession") ||
        localStorage.getItem("campusHubSession"),
    );
    try {
      const response = await fetch(
        `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/courses/${encodeURIComponent(code)}/`,
        {
          headers: { Authorization: `Bearer ${session.accessToken}` },
        },
      );
      if (response.ok) {
        const course = await response.json();
        if (document.getElementById("courseName"))
          document.getElementById("courseName").value = course.course_name;
        if (document.getElementById("courseCode"))
          document.getElementById("courseCode").value = course.course_code;
        if (document.getElementById("description"))
          document.getElementById("description").value = course.description;
        if (document.getElementById("creditHours"))
          document.getElementById("creditHours").value = course.credit_hours;
        if (document.getElementById("semester"))
          document.getElementById("semester").value = course.semester;
        if (document.getElementById("department"))
          document.getElementById("department").value = course.department;
        if (document.getElementById("isActive"))
          document.getElementById("isActive").value =
            course.is_active.toString();
      }
    } catch (error) {
      console.error("Error loading course:", error);
    }
  }

  saveBtn?.addEventListener("click", (e) => {
    e.preventDefault();
    saveSubject();
  });
  cancelBtn?.addEventListener("click", () => {
    sessionStorage.removeItem("editCourseCode");
    window.location.href = "subjects-list.html";
  });
  resetBtn?.addEventListener("click", () => {
    courseForm.reset();
  });
});
