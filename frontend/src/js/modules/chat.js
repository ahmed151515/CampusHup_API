document.addEventListener('DOMContentLoaded', () => {

    const API = "https://campus-hup-api--ahmedarafa20044.replit.app";

    const toggleChatBtn = document.getElementById('toggleChatBtn');
    const chatWindow = document.getElementById('chatWindow');
    const closeChatBtn = document.getElementById('closeChatBtn');
    const chatInput = document.querySelector('.chat-input-row input');
    const sendBtn = document.querySelector('.chat-send-btn');
    const suggestions = document.querySelectorAll('.chat-suggestions button');

    if (!toggleChatBtn || !chatWindow || !closeChatBtn) return;

    toggleChatBtn.onclick = () => {
        chatWindow.style.display =
            (chatWindow.style.display === 'flex') ? 'none' : 'flex';
    };

    closeChatBtn.onclick = () => {
        chatWindow.style.display = 'none';
    };

    const getSession = () =>
        JSON.parse(
            sessionStorage.getItem("campusHubSession") ||
            localStorage.getItem("campusHubSession")
        );

    const appendMessage = (text, type) => {

        const body = document.querySelector('.chat-body-content');
        if (!body) return;

        const row = document.createElement('div');
        row.className = type === 'user'
            ? 'chat-row user-msg-row'
            : 'chat-row bot-msg-row';

        if (type === 'user') {
            row.innerHTML = `
                <div class="chat-bubble user-bubble"></div>
                <img src="../../assets/images/WappGPT - logo.svg" class="chat-avatar" />
            `;
        } else {
            row.innerHTML = `
                <img src="../../assets/images/WappGPT - logo.svg" class="chat-avatar" />
                <div class="chat-bubble bot-bubble"></div>
            `;
        }

        row.querySelector('.chat-bubble').textContent = text;

        body.appendChild(row);
        body.scrollTop = body.scrollHeight;
    };

    const appendLoading = () => {
        const body = document.querySelector('.chat-body-content');

        const row = document.createElement('div');
        row.className = 'chat-row bot-msg-row loading-row';
        row.innerHTML = `
            <img src="../../assets/images/WappGPT - logo.svg" class="chat-avatar" />
            <div class="chat-bubble bot-bubble">typing...</div>
        `;

        body.appendChild(row);
        body.scrollTop = body.scrollHeight;

        return row;
    };

    const sendToBot = async (message) => {

        const session = getSession();

        try {
            const res = await fetch(`${API}/api/v1/chatbot/chat/`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": session?.accessToken
                        ? `Bearer ${session.accessToken}`
                        : ""
                },
                body: JSON.stringify({ message })
            });

            if (!res.ok) {
                return "Sorry, I couldn't process your request.";
            }

            const data = await res.json();
            return data.response;

        } catch (err) {
            console.error(err);
            return "Network error occurred.";
        }
    };

    const sendMessage = async () => {

        const text = chatInput?.value.trim();
        if (!text) return;

        appendMessage(text, 'user');
        chatInput.value = '';

        const loadingRow = appendLoading();

        const reply = await sendToBot(text);

        loadingRow.remove();

        appendMessage(reply, 'bot');
    };

    sendBtn?.addEventListener('click', sendMessage);

    chatInput?.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            sendMessage();
        }
    });

    suggestions.forEach(btn => {
        btn.addEventListener('click', () => {
            if (chatInput) chatInput.value = btn.textContent.trim();
            sendMessage();
        });
    });
});