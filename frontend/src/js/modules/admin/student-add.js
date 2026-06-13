document.addEventListener("DOMContentLoaded", async () => {
  const API = "https://campus-hup-api--ahmedarafa20044.replit.app";

  const form = document.getElementById("studentForm");

  const session = JSON.parse(
    sessionStorage.getItem("campusHubSession") ||
      localStorage.getItem("campusHubSession") ||
      "{}",
  );
  const btnCancel = document.getElementById("btnCancel");

  btnCancel?.addEventListener("click", () => {
    window.location.href = "students-list.html";
  });
  const btnReset = document.getElementById("btnReset");

  btnReset?.addEventListener("click", () => {
    form.reset();

    CampusHub.showToast("Form reset", "success");
  });

  const params = new URLSearchParams(window.location.search);

  const studentId = params.get("id");
  const isEdit = !!studentId;

  // =========================
  // INPUTS
  // =========================
  const firstName = form.querySelector('[name="firstName"]');
  const lastName = form.querySelector('[name="lastName"]');
  const studentIdInput = form.querySelector('[name="studentId"]');
  const email = form.querySelector('[name="email"]');
  const department = form.querySelector('[name="department"]');
  const joinDateYear = form.querySelector('[name="joinDateYear"]');

  // =========================
  // LOAD STUDENT (EDIT)
  // =========================
  async function loadStudent() {
    if (!isEdit) return;

    try {
      const res = await fetch(`${API}/api/v1/accounts/students/${studentId}/`, {
        headers: {
          Authorization: `Bearer ${session.accessToken}`,
        },
      });

      const data = await res.json();

      if (!res.ok) throw new Error();

      firstName.value = data.first_name || "";
      lastName.value = data.last_name || "";
      studentIdInput.value = data.college_id || "";
      email.value = data.email || "";
      department.value = data.department || "";
      joinDateYear.value = data.student_profile?.join_date_year || "";
    } catch (err) {
      console.error(err);
      CampusHub.showToast("Failed to load student", "error");
    }
  }

  // =========================
  // SUBMIT
  // =========================
  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const payload = {
      college_id: studentIdInput.value.trim(),
      first_name: firstName.value.trim(),
      last_name: lastName.value.trim(),
      email: email.value.trim(),
      department: department.value.trim(),
      student_profile: {
        join_date_year: Number(joinDateYear.value) || new Date().getFullYear(),
      },
    };

    try {
      const res = await fetch(
        isEdit
          ? `${API}/api/v1/accounts/students/${studentId}/`
          : `${API}/api/v1/accounts/students/`,
        {
          method: isEdit ? "PATCH" : "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${session.accessToken}`,
          },
          body: JSON.stringify(payload),
        },
      );

      if (res.ok) {
        CampusHub.showToast(
          isEdit ? "Student updated" : "Student created",
          "success",
        );
        setTimeout(() => {
          window.location.href = "students-list.html";
        }, 800);
      } else {
        const err = await res.json();
        console.log(err);
        CampusHub.showToast("Error saving student", "error");
      }
    } catch (err) {
      console.error(err);
      CampusHub.showToast("Server error", "error");
    }
  });

  // =========================
  // INIT
  // =========================
  loadStudent();
});
