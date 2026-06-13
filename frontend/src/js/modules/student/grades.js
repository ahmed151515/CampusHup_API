let allCourses = [];

document.addEventListener("DOMContentLoaded", () => {
  initGrades();
  initFilters();
});


function getSession() {
  return JSON.parse(sessionStorage.getItem("campusHubSession"));
}


async function initGrades() {
  try {
    const session = getSession();

    const gpa = session?.user?.student_profile?.gpa || "0.00";

    const headers = {
      Authorization: `Bearer ${session?.accessToken}`,
    };

    const enrollRes = await fetch(
      "https://campus-hup-api--ahmedarafa20044.replit.app/api/v2/enrollments/",
      { headers }
    );

    const enrollments = await enrollRes.json();

    const courseRes = await fetch(
      "https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/courses/",
      { headers }
    );

    const courses = await courseRes.json();

    allCourses = mergeData(enrollments, courses);

    fillTopCards(gpa, allCourses);
    fillExistingCourseCards(allCourses);
  } catch (err) {
    console.error("Grades Error:", err);
  }
}

function mergeData(enrollments, courses) {
  return enrollments.map((enroll) => {
    const courseInfo = courses.find(
      (c) => c.course_code === enroll.course_code
    );

    return {
      ...enroll,
      course_name: courseInfo?.course_name || enroll.course,
      credit_hours: courseInfo?.credit_hours || enroll.credits || 3,
      semester: courseInfo?.semester || enroll.semester,
      academic_year: courseInfo?.academic_year || enroll.academic_year,
    };
  });
}

function initFilters() {
  const selects = document.querySelectorAll(".select");

  selects.forEach((select) => {
    select.addEventListener("change", applyFilters);
  });
}

function applyFilters() {
  const selects = document.querySelectorAll(".select");

  const semester = selects[0]?.value; 
  const yearText = selects[1]?.selectedOptions[0]?.text; 

  let filtered = [...allCourses];

  if (semester && semester !== "all") {
    filtered = filtered.filter((c) =>
      String(c.semester || "").toLowerCase().includes(semester)
    );
  }

  if (yearText && yearText !== "all") {
    filtered = filtered.filter((c) =>
      String(c.academic_year || "").includes(yearText)
    );
  }

  fillExistingCourseCards(filtered);
}


function fillTopCards(gpa, courses) {
  const cards = document.querySelectorAll(".grid-container .card");

  if (!cards.length) return;

  if (cards[0]) {
    const p = cards[0].querySelectorAll("p");
    if (p[1]) p[1].innerText = gpa;
  }

  if (cards[1]) {
    const totalCredits = courses.reduce(
      (sum, c) => sum + (c.credit_hours || 3),
      0
    );

    const p = cards[1].querySelectorAll("p");
    if (p[1]) p[1].innerText = totalCredits;
  }

  if (cards[2]) {
    const p = cards[2].querySelectorAll("p");
    if (p[1]) p[1].innerText = courses.length;
  }

  if (cards[3]) {
    const best = courses.reduce((a, b) =>
      gradeToNum(b.grade) > gradeToNum(a.grade || "F") ? b : a
    );

    const p = cards[3].querySelectorAll("p");
    if (p[1]) p[1].innerText = best?.grade || "-";
    if (p[2]) p[2].innerText = best?.course_name || "-";
  }
}


function fillExistingCourseCards(courses) {
  const cards = document.querySelectorAll(".course-card");

  cards.forEach((card, index) => {
    const c = courses[index];
    if (!c) return;

    const name = card.querySelector(".course-item.name");
    const code = card.querySelector(".course-item.code");
    const credits = card.querySelector(".course-item.credits");
    const gpa = card.querySelector(".gpa");
    const grade = card.querySelector(".grade-label");
    const progress = card.querySelector(".progress-fill");

    if (name) name.innerText = c.course_name || "-";

    if (code) code.innerText = c.course_code || "-";

    if (credits)
      credits.innerText = `${c.credit_hours || 3} credit hrs.`;

    if (gpa) gpa.innerText = c.gpa ?? "-";

    if (grade) grade.innerText = c.grade ?? "-";

    if (progress) {
      progress.style.width = `${gradeToPercent(c.grade)}%`;
    }
  });
}

function gradeToPercent(g) {
  return {
    "A+": 100,
    A: 95,
    "A-": 90,
    "B+": 85,
    B: 80,
    "B-": 75,
    "C+": 70,
    C: 65,
    D: 60,
    F: 40,
  }[g] || 50;
}

function gradeToNum(g) {
  return {
    "A+": 4,
    A: 3.7,
    "A-": 3.5,
    "B+": 3.3,
    B: 3,
    "B-": 2.7,
    "C+": 2.3,
    C: 2,
    D: 1,
    F: 0,
  }[g] || 0;
}