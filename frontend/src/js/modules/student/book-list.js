document.addEventListener('DOMContentLoaded', async () => {

    const tbody = document.getElementById('my-custom-books-body');

    const params = new URLSearchParams(window.location.search);
    const courseCode = params.get('subject');

    function getToken() {
        const session = JSON.parse(sessionStorage.getItem("campusHubSession") || "{}");
        return session.accessToken;
    }

    const token = getToken();

    if (!courseCode) {
        tbody.innerHTML = `<tr><td colspan="5">No subject selected</td></tr>`;
        return;
    }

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
            tbody.innerHTML = `
                <tr>
                    <td colspan="5" style="color:red; text-align:center;">
                        Error loading books
                    </td>
                </tr>
            `;
            return;
        }

        render(data);

    } catch (err) {
        console.error(err);
        tbody.innerHTML = `
            <tr>
                <td colspan="5" style="color:red; text-align:center;">
                    Server connection error
                </td>
            </tr>
        `;
    }

    function render(data) {

        if (!data || data.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="5" style="text-align:center;">
                        No books found for this course
                    </td>
                </tr>
            `;
            return;
        }

        tbody.innerHTML = data.map((book, index) => `
            <tr>
                <td>${index + 1}</td>
                <td>${book.title}</td>
                <td>${book.uploaded_by || '--'}</td>
                <td>${new Date(book.uploaded_at).toLocaleDateString()}</td>
                <td>
                    <img 
                        src="../../assets/icons/Group 30060.png"
                        class="view-book-icon"
                        data-id="${book.id}"
                        style="cursor:pointer; width:24px;"
                    />
                </td>
            </tr>
        `).join('');

        document.querySelectorAll('.view-book-icon').forEach(icon => {
            icon.addEventListener('click', (e) => {
                const id = e.target.getAttribute('data-id');

                window.location.href =
                    `book.html?subject=${courseCode}&id=${id}`;
            });
        });
    }

});