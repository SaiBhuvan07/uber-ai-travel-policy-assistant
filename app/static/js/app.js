const chatMessages = document.getElementById("chatMessages");
const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");
const loading = document.getElementById("loading");


function addMessage(message, sender) {

    const messageDiv = document.createElement("div");

    messageDiv.classList.add("message");

    if (sender === "user") {
        messageDiv.classList.add("user-message");
    } else {
        messageDiv.classList.add("assistant-message");
    }

    const label = document.createElement("div");
    label.classList.add("message-label");
    label.textContent = sender === "user" ? "You" : "Assistant";

    const content = document.createElement("div");
    content.textContent = message;

    messageDiv.appendChild(label);
    messageDiv.appendChild(content);

    chatMessages.appendChild(messageDiv);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


async function sendQuestion() {

    const question = questionInput.value.trim();

    if (!question) {
        return;
    }

    addMessage(question, "user");

    questionInput.value = "";

    sendBtn.disabled = true;
    loading.classList.remove("hidden");

    try {

        const response = await fetch("/ask", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Request failed.");
        }

        addMessage(data.answer, "assistant");

    } catch (error) {

        addMessage(
            "Error: " + error.message,
            "assistant"
        );

    } finally {

        sendBtn.disabled = false;
        loading.classList.add("hidden");
        questionInput.focus();

    }
}


async function clearChat() {

    const confirmed = confirm(
        "Are you sure you want to clear this conversation?"
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch("/clear", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to clear conversation.");
        }

        chatMessages.innerHTML = "";

        addMessage(
            "Conversation cleared. How can I help you?",
            "assistant"
        );

    } catch (error) {

        alert(error.message);

    }
}


sendBtn.addEventListener("click", sendQuestion);

clearBtn.addEventListener("click", clearChat);

questionInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        sendQuestion();
    }

});
