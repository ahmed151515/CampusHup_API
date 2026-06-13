document.addEventListener('DOMContentLoaded', () => {

    const params = new URLSearchParams(window.location.search);
    const courseCode = params.get('subject');

    const uploadBtn = document.getElementById("uploadBtn");
    const titleInput = document.getElementById("title");
    const fileInput = document.getElementById("file");

    if (!courseCode) {
        alert("No course selected");
        return;
    }

    function getToken() {
        const session = JSON.parse(sessionStorage.getItem("campusHubSession") || "{}");
        return session.accessToken;
    }

    uploadBtn?.addEventListener("click", async () => {

        const title = titleInput?.value;
        const file = fileInput?.files[0];

        console.log("UPLOAD CLICKED");

        if (!title || !file) {
            alert("Please enter title and select file");
            return;
        }

        const formData = new FormData();
        formData.append("title", title);
        formData.append("file", file);

        try {
            const res = await fetch(
                `https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/${courseCode}/contents/`,
                {
                    method: "POST",
                    headers: {
                        Authorization: `Bearer ${getToken()}`
                    },
                    body: formData
                }
            );

            const data = await res.json();

            if (!res.ok) {
                console.log(data);
                throw new Error("Upload failed");
            }

            alert("Book uploaded successfully 🎉");

            window.location.href =
                `book-list.html?subject=${courseCode}`;

        } catch (err) {
            console.error(err);
            alert("Error uploading book");
        }
    });

});