document.addEventListener('DOMContentLoaded', async () => {

    const params = new URLSearchParams(window.location.search);

    const courseCode = params.get('subject');
    const id = params.get('id');

    const viewerEl = document.getElementById('materialViewer');
    const viewerLabel = document.getElementById('viewerLabel');

    function getToken() {
        const session = JSON.parse(
            sessionStorage.getItem("campusHubSession") || "{}"
        );
        return session.accessToken;
    }

    try {

        const res = await fetch(
            `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${courseCode}/contents/${id}/`,
            {
                headers: {
                    Authorization: `Bearer ${getToken()}`
                }
            }
        );

        const book = await res.json();

        if (!res.ok) {
            viewerEl.innerHTML = `
                <p style="color:red;">
                    Error loading book
                </p>
            `;
            return;
        }

        if (viewerLabel) {
            viewerLabel.textContent = book.title;
        }

        const viewerUrl =
            `https://docs.google.com/gview?embedded=true&url=${encodeURIComponent(book.file)}`;

        viewerEl.innerHTML = `
            <div class="viewer-meta">
                <h3>${book.title}</h3>
                <p>
                    Uploaded:
                    ${new Date(book.uploaded_at).toLocaleDateString()}
                </p>
            </div>

            <iframe
                src="${viewerUrl}"
                width="100%"
                height="650"
                style="
                    border:none;
                    border-radius:10px;
                    background:white;
                ">
            </iframe>
        `;

    } catch (err) {

        console.error(err);

        viewerEl.innerHTML = `
            <p style="color:red;">
                Connection error
            </p>
        `;
    }

});