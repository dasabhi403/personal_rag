document.addEventListener("DOMContentLoaded", () => {
    const messageForm = document.getElementById("message-form");
    const messageInput = document.getElementById("message-input");
    const chatBox = document.getElementById("chat-box");

    const socket = new WebSocket(`ws://${window.location.host}/ws`);

    socket.onopen = (event) => {
        console.log("WebSocket connection opened:", event);
        appendMessage("System", "Connected to the chat server.");
    };

    socket.onmessage = (event) => {
        const message = event.data;
        // If the bot is still thinking, update the last message.
        const lastMessage = chatBox.lastElementChild;
        if (lastMessage && lastMessage.innerHTML.includes("Thinking...")) {
            lastMessage.innerHTML = `<strong>Bot:</strong> ${message.replace("Bot: ", "")}`;
        } else {
            appendMessage("Bot", message.replace("Bot: ", ""));
        }
    };

    socket.onclose = (event) => {
        console.log("WebSocket connection closed:", event);
        appendMessage("System", "Connection to the chat server has been lost.");
    };

    socket.onerror = (error) => {
        console.error("WebSocket error:", error);
        appendMessage("System", "An error occurred with the chat server connection.");
    };

    messageForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const message = messageInput.value.trim();
        if (!message) return;

        appendMessage("You", message);
        socket.send(message);
        messageInput.value = "";
    });

    function appendMessage(sender, message) {
        const messageElement = document.createElement("div");
        messageElement.innerHTML = `<strong>${sender}:</strong> ${message}`;
        chatBox.appendChild(messageElement);
        chatBox.scrollTop = chatBox.scrollHeight;
    }
});
