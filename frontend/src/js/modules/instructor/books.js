document.addEventListener('DOMContentLoaded', async () => {

    const params = new URLSearchParams(window.location.search);
    const courseCode = params.get('subject');
    const id = params.get('id');

    const container = document.querySelector(".instructorInfo_content");
    const titleEl = document.querySelector("#bookViewTitle");
    const dateEl = document.querySelector("#bookViewDate");

    function getToken() {
        const session = JSON.parse(sessionStorage.getItem("campusHubSession") || "{}");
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
            container.innerHTML = `<p style="color:red;">Error loading book</p>`;
            return;
        }

        if (titleEl) titleEl.textContent = book.title;
        if (dateEl) dateEl.textContent = new Date(book.uploaded_at).toLocaleDateString();

        const viewerUrl = `https://docs.google.com/gview?embedded=true&url=${encodeURIComponent(book.file)}`;

        container.innerHTML = `
            <div style="display:flex; flex-direction:column; gap:15px;">

               

                <iframe 
                    src="${viewerUrl}"
                    width="100%"
                    height="650px"
                    style="border:none; border-radius:10px;">
                </iframe>

                

            </div>
        `;

    } catch (err) {
        console.error(err);
        container.innerHTML = `<p style="color:red;">Connection error</p>`;
    }
});