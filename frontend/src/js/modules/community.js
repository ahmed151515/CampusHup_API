import { initializeApp } from "https://www.gstatic.com/firebasejs/12.14.0/firebase-app.js";
import {
    getDatabase,
    ref,
    push,
    onValue
} from "https://www.gstatic.com/firebasejs/12.14.0/firebase-database.js";

const firebaseConfig = {
    apiKey: "AIzaSyC-RoxodCEVoP2X7RyEQFKDgM2Cu_l7wA",
    authDomain: "campus-a2603.firebaseapp.com",
    databaseURL: "https://campus-a2603-default-rtdb.firebaseio.com",
    projectId: "campus-a2603",
    storageBucket: "campus-a2603.firebasestorage.app",
    messagingSenderId: "22182677239",
    appId: "1:22182677239:web:4cda7c13715e1885f3e1f2",
    measurementId: "G-1Z6NFPDEG7"
};

const app = initializeApp(firebaseConfig);
const db = getDatabase(app);

function parseJwt(token) {
    try {
        const base64Url = token.split(".")[1];
        const base64 = base64Url.replace(/-/g, "+").replace(/_/g, "/");
        const jsonPayload = decodeURIComponent(
            window.atob(base64)
                .split("")
                .map(c => "%" + ("00" + c.charCodeAt(0).toString(16)).slice(-2))
                .join("")
        );
        return JSON.parse(jsonPayload);
    } catch {
        return null;
    }
}

document.addEventListener("DOMContentLoaded", () => {

    const API_BASE = "https://campus-hup-api--ahmedarafa20044.replit.app";

    const groupListContainer = document.querySelector(".chats");
    const chatContainer = document.getElementById("chat-message");
    const sendBtn = document.getElementById("sendBtn");
    const inputSend = document.getElementById("inputSend");
    const chatTitle = document.getElementById("chat-title");

    const session =
        JSON.parse(
            sessionStorage.getItem("campusHubSession") ||
            localStorage.getItem("campusHubSession")
        ) || {};

    const user = session.user || {};

    const currentUser = {
        id: user.college_id,
        first_name: user.first_name || "",
        last_name: user.last_name || "",
        full_name: `${user.first_name || ""} ${user.last_name || ""}`.trim(),
        role: session.role,
        token: session.accessToken || ""
    };

    console.log("Logged user:", currentUser);

    let activeCourseCode = null;

    const loadGroups = async () => {
        try {
            const res = await fetch(`${API_BASE}/api/v1/courses/`, {
                headers: {
                    Authorization: `Bearer ${currentUser.token}`
                }
            });

            const data = await res.json();
            const groups = Array.isArray(data) ? data : (data.results || []);

            groupListContainer.innerHTML = groups.map(group => `
                <div class="chat my-card border rounded-4 d-flex mb-2"
                    data-code="${group.course_code}"
                    data-name="${group.course_name}"
                    style="cursor:pointer;">

                    <div class="text-card flex-grow-1 p-3">
                        <h6 class="fw-bold">${group.course_name}</h6>
                        <span>${group.course_code}</span>
                    </div>

                </div>
            `).join("");

        } catch (err) {
            console.error("Error loading groups:", err);
        }
    };

    const loadMessages = (courseCode) => {

        activeCourseCode = courseCode;

        onValue(ref(db, "chats/" + courseCode), snapshot => {

            const data = snapshot.val();
            chatContainer.innerHTML = "";

            if (!data) return;

            Object.values(data).forEach(msg => {

                const senderName =
                    msg.sender?.first_name ||
                    msg.sender?.full_name ||
                    `${msg.sender?.first_name || ""} ${msg.sender?.last_name || ""}`.trim() ||
                    "Unknown";

                const isSent =
                    String(msg.sender?.college_id) === String(currentUser.id);

                chatContainer.insertAdjacentHTML("beforeend", `
                    <div class="message-wrapper ${isSent ? "sent" : "received"} d-flex my-2">

                        <div class="message-bubble p-3 rounded-4">

                            <div class="fw-bold mb-1">
                                ${senderName}
                            </div>

                            <div class="message-text">
                                ${msg.content}
                            </div>

                            <div class="text-end mt-1">
                                <small>
                                    ${new Date(msg.created_at).toLocaleTimeString([], {
                                        hour: "2-digit",
                                        minute: "2-digit"
                                    })}
                                </small>
                            </div>

                        </div>

                    </div>
                `);
            });

            chatContainer.scrollTop = chatContainer.scrollHeight;
        });
    };

    groupListContainer.addEventListener("click", (e) => {

        const el = e.target.closest(".chat");
        if (!el) return;

        activeCourseCode = el.dataset.code;

        if (chatTitle) {
            chatTitle.innerText = el.dataset.name;
        }

        loadMessages(activeCourseCode);
    });

    sendBtn.addEventListener("click", () => {

        const text = inputSend.value.trim();

        if (!text || !activeCourseCode) return;

        push(ref(db, "chats/" + activeCourseCode), {
            content: text,

            sender: {
                college_id: currentUser.id,
                first_name: currentUser.first_name,
                last_name: currentUser.last_name,
                full_name: currentUser.full_name,
                role: currentUser.role
            },

            created_at: new Date().toISOString()
        });

        inputSend.value = "";
    });

    loadGroups();
});