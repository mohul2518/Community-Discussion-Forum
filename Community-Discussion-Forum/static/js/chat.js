
document.addEventListener("DOMContentLoaded", function () {
    const socket = io();

    const chatForm = document.getElementById("chat-form");
    const messageInput = document.getElementById("message-input");
    const messagesContainer = document.getElementById("chat-messages");
    const status = document.getElementById("chat-status");

    function scrollToBottom() {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    scrollToBottom();

    socket.on("connect", function () {
        status.textContent = "Connected to live chat";
        status.style.color = "#16a34a";

        socket.emit("room:join", "general");
    });

    socket.on("disconnect", function () {
        status.textContent = "Disconnected. Reconnecting...";
        status.style.color = "#dc2626";
    });

    chatForm.addEventListener("submit", function (event) {
        event.preventDefault();

        const message = messageInput.value.trim();

        if (!message) {
            return;
        }

        socket.emit("message:send", {
            text: message
        });

        messageInput.value = "";
        messageInput.focus();
    });

    socket.on("message:new", function (data) {
        const messageBox = document.createElement("div");
        messageBox.style.padding = "10px";
        messageBox.style.borderBottom = "1px solid #e2e8f0";

        const username = document.createElement("strong");
        username.textContent = data.username + " ";

        const time = document.createElement("small");
        time.style.color = "#64748b";
        time.textContent = data.time || "";

        const text = document.createElement("p");
        text.style.whiteSpace = "pre-wrap";
        text.textContent = data.text;

        messageBox.appendChild(username);
        messageBox.appendChild(time);
        messageBox.appendChild(text);

        messagesContainer.appendChild(messageBox);

        scrollToBottom();
    });

    socket.on("connect_error", function () {
        status.textContent = "Unable to connect. Please refresh the page.";
        status.style.color = "#dc2626";
    });
});
