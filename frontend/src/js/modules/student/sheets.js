const API_BASE =
  "https://campus-hup-api--ahmedarafa20044.replit.app/api/v1";

document.addEventListener("DOMContentLoaded", () => {
  const catalogEl = document.getElementById("materialCatalog");
  const viewerEl = document.getElementById("materialViewer");
  const viewerLabel = document.getElementById("viewerLabel");
  const subjectFilter = document.getElementById("subjectFilter");

  if (!catalogEl || !viewerEl) {
    console.error("Missing sheet container in HTML");
    return;
  }

  const params = new URLSearchParams(window.location.search);
  const courseCode = params.get("course") || params.get("subject");

  let sheets = [];
  let activeSheetId = null;
  let zoom = 100;

  function getToken() {
    try {
      const session = JSON.parse(
        sessionStorage.getItem("campusHubSession")
      );
      return session?.accessToken || null;
    } catch {
      return null;
    }
  }

  async function fetchSheets() {
    const token = getToken();

    if (!token) {
      console.error("No access token found");
      return;
    }

    if (!courseCode) {
      console.error("Missing course code in URL");
      return;
    }

    try {
      const res = await fetch(
        `${API_BASE}/${courseCode}/contents/`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!res.ok) {
        console.error("Failed to fetch sheets:", res.status);
        return;
      }

      sheets = await res.json();

      console.log("Sheets loaded:", sheets);

      renderCatalog(sheets);

      if (sheets.length) {
        openSheet(sheets[0]);
      } else {
        viewerEl.innerHTML = `<p>No sheets found</p>`;
      }
    } catch (err) {
      console.error("Fetch error:", err);
    }
  }

  function renderCatalog(list) {
    catalogEl.innerHTML = "";

    list.forEach((sheet) => {
      const btn = document.createElement("button");

      btn.className =
        "material-item" +
        (sheet.id === activeSheetId ? " active" : "");

      btn.innerHTML = `
        ${sheet.title || "Untitled"}
        <small>${sheet.uploaded_by || "Instructor"}</small>
      `;

      btn.onclick = () => openSheet(sheet);

      catalogEl.appendChild(btn);
    });
  }

  function openSheet(sheet) {
    if (!sheet) return;

    activeSheetId = sheet.id;

    const fileUrl = sheet.file;

    viewerLabel.textContent = sheet.title || "Sheet";

    let html = `
      <div class="viewer-meta">
        <h3>${sheet.title || "Untitled Sheet"}</h3>
        <p>Uploaded by: ${sheet.uploaded_by || "Instructor"}</p>
      </div>
    `;

    if (fileUrl) {
      html += `
        <iframe
          src="https://docs.google.com/gview?url=${encodeURIComponent(
            fileUrl
          )}&embedded=true"
          width="100%"
          height="600px">
        </iframe>

        <p style="margin-top:10px">
          <a href="${fileUrl}" target="_blank">Open file in new tab</a>
        </p>
      `;
    } else {
      html += `<p>No preview available</p>`;
    }

    viewerEl.innerHTML = html;
  }

  document.getElementById("zoomInBtn")?.addEventListener("click", () => {
    zoom = Math.min(200, zoom + 10);
    viewerEl.style.zoom = zoom / 100;
  });

  document.getElementById("zoomOutBtn")?.addEventListener("click", () => {
    zoom = Math.max(50, zoom - 10);
    viewerEl.style.zoom = zoom / 100;
  });

  fetchSheets();
});