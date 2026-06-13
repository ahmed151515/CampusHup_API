document.addEventListener('DOMContentLoaded', async () => {

    const tbody = document.querySelector('.students-table tbody');
    const uploadBtn = document.querySelector('[data-upload-book]');

    const params = new URLSearchParams(window.location.search);
    const courseCode = params.get('subject');

    if (!courseCode) {
        alert("No course selected");
        return;
    }

    function getToken() {
        const session = JSON.parse(sessionStorage.getItem("campusHubSession") || "{}");
        return session.accessToken;
    }

    const token = getToken();

    // ================= UPLOAD NAV =================
    if (uploadBtn) {
        uploadBtn.addEventListener('click', () => {
            window.location.href =
                `upload-book.html?subject=${courseCode}`;
        });
    }

    // ================= LOAD DATA =================
    async function loadBooks() {
        try {
            const res = await fetch(
                `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${courseCode}/contents/`,
                {
                    method: "GET",
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                }
            );

            const data = await res.json();

            if (!res.ok) {
                alert("Unauthorized or error loading data");
                return;
            }

            render(data);

        } catch (err) {
            console.error(err);
            tbody.innerHTML = `
                <tr>
                    <td colspan="5" style="text-align:center; color:red;">
                        Error loading books
                    </td>
                </tr>
            `;
        }
    }

    // ================= RENDER =================
    function render(data) {

        tbody.innerHTML = data.length ? data.map((book, i) => `
            <tr>
                <td>${(i + 1).toString().padStart(2, '0')}</td>
                <td>${book.title}</td>
                <td>${book.file?.split('/').pop() || 'PDF'}</td>
                <td>${book.uploaded_by || '--'}</td>
                <td>
                    <div style="display:flex; gap:10px; align-items:center;">

                        <!-- VIEW -->
                        <img src="../../assets/images/eye.svg"
                             class="view-btn"
                             data-id="${book.id}"
                             style="cursor:pointer;" />

                        <!-- DELETE -->
                        <img src="../../assets/images/delete_icon_184061 1.svg"
                             class="delete-btn"
                             data-id="${book.id}"
                             style="cursor:pointer;" />

                    </div>
                </td>
            </tr>
        `).join('') : `
            <tr>
                <td colspan="5" style="text-align:center;">
                    No materials found
                </td>
            </tr>
        `;
    }

    // ================= CLICK EVENTS (VIEW + DELETE) =================
    tbody.addEventListener('click', async (e) => {

        // ===== VIEW =====
        if (e.target.classList.contains('view-btn')) {
            const id = e.target.getAttribute('data-id');

            window.location.href =
                `books.html?subject=${courseCode}&id=${id}`;
        }

        // ===== DELETE =====
        if (e.target.classList.contains('delete-btn')) {

            const id = e.target.getAttribute('data-id');

            if (!confirm("Are you sure you want to delete this book?")) return;

            try {
                const res = await fetch(
                    `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${courseCode}/contents/${id}/`,
                    {
                        method: "DELETE",
                        headers: {
                            Authorization: `Bearer ${token}`
                        }
                    }
                );

                if (!res.ok) {
                    throw new Error("Delete failed");
                }

                // remove row instantly from UI
                e.target.closest("tr").remove();

            } catch (err) {
                console.error(err);
                alert("Error deleting book");
            }
        }

    });

    // INIT LOAD
    loadBooks();
});