
// =========================================
// 1. GET HTML ELEMENTS
// =========================================

const uploadButton = document.getElementById("upload-button");
const documentUpload = document.getElementById("document-upload");
const documentList = document.getElementById("document-list");

const chatInput = document.getElementById("chat-input");
const sendButton = document.getElementById("send-button");
const chatMessages = document.getElementById("chat-messages");

const welcomeScreen = document.getElementById("welcome-screen");
const newChatButton = document.getElementById("new-chat-button");
const myDocumentsButton = document.getElementById("my-documents-button");

const documentsSection = document.querySelector(".documents-section");
// =========================================
// CONVERSATION MEMORY
// =========================================

let conversationHistory = [];
// =========================================
// 2. DOCUMENT UPLOAD INTERACTION
// =========================================

uploadButton.addEventListener("click", () => {
    documentUpload.click();
});

documentUpload.addEventListener("change", async () => {

    const files = Array.from(documentUpload.files);

    for (const file of files) {

        const documentItem = document.createElement("div");
        documentItem.className = "document-item";

        const documentInfo = document.createElement("div");
        documentInfo.className = "document-info";

        const fileName = document.createElement("p");
        fileName.textContent = file.name;

        const fileStatus = document.createElement("small");
        fileStatus.textContent = "Uploading and processing...";

        documentInfo.append(fileName, fileStatus);

        const icon = document.createElement("span");
        icon.textContent = "▤";

        documentItem.append(icon, documentInfo);
        documentList.appendChild(documentItem);

        const formData = new FormData();
        formData.append("file", file);

        try {

            const response = await fetch("/upload", {
                method: "POST",
                body: formData
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Upload failed.");
            }

            if (result.status === "success") {

                fileStatus.textContent =
                    `Indexed successfully • ${result.chunks} chunks`;

                fileStatus.classList.add("upload-success");

                showReadyMessage();

            } else if (result.status === "duplicate") {

                fileStatus.textContent =
                    "Already indexed • Ready to use";

                fileStatus.classList.add("upload-success");

            }

        } catch (error) {

            fileStatus.textContent = error.message;
            fileStatus.classList.add("upload-error");

        }

    }

    documentUpload.value = "";

});


// =========================================
// DOCUMENT READY MESSAGE
// =========================================

function showReadyMessage() {

    let readyMessage = document.getElementById("document-ready");

    if (!readyMessage) {

        readyMessage = document.createElement("div");
        readyMessage.id = "document-ready";
        readyMessage.className = "document-ready";

        readyMessage.textContent =
            "Your document is ready! You can now ask questions about it.";

        documentList.after(readyMessage);

    }

}


// =========================================
// 3. FORMAT FILE SIZE
// =========================================

function formatFileSize(bytes) {

    if (bytes < 1024) {
        return bytes + " B";
    }

    if (bytes < 1024 * 1024) {
        return (bytes / 1024).toFixed(1) + " KB";
    }

    return (bytes / (1024 * 1024)).toFixed(1) + " MB";
}


// =========================================
// 4. SAFELY DISPLAY USER CONTENT
// =========================================

function escapeHTML(value) {

    return value.replace(/[&<>"']/g, (character) => {

        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        };

        return entities[character];

    });

}


// =========================================
// 5. DISPLAY CHAT MESSAGE
// =========================================

function displayMessage(message, sender) {

    const messageElement = document.createElement("div");

    messageElement.classList.add("message");

    if (sender === "user") {
        messageElement.classList.add("user-message");
    } else {
        messageElement.classList.add("assistant-message");
    }

    messageElement.textContent = message;

    chatMessages.appendChild(messageElement);

    // Hide welcome screen after first message
    welcomeScreen.style.display = "none";

    // Scroll to latest message
    chatMessages.scrollTop = chatMessages.scrollHeight;

}

// =========================================
// 6. SEND MESSAGE
// =========================================

async function sendMessage() {

    const question = chatInput.value.trim();

    if (!question || sendButton.disabled) {
        return;
    }

    // Previous conversation only
    const chatHistory = conversationHistory
        .map(message => `${message.sender}: ${message.text}`)
        .join("\n");

    displayMessage(question, "user");

    conversationHistory.push({
        sender: "user",
        text: question
    });

    chatInput.value = "";
    chatInput.style.height = "auto";

    sendButton.disabled = true;

    // Show AI thinking indicator
    showThinkingIndicator();

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question,
                chat_history: chatHistory
            })

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Something went wrong.");
        }

        // Remove thinking indicator
        removeThinkingIndicator();

        displayMessage(result.answer, "assistant");

        conversationHistory.push({
            sender: "assistant",
            text: result.answer
        });

    } catch (error) {

        removeThinkingIndicator();

        displayMessage(
            `Unable to process your question: ${error.message}`,
            "assistant"
        );

    } finally {

        sendButton.disabled = false;
        chatInput.focus();

    }

}
// =========================================
// AI THINKING INDICATOR
// =========================================

function showThinkingIndicator() {

    const indicator = document.createElement("div");

    indicator.id = "thinking-indicator";
    indicator.className = "message assistant-message thinking-message";

    indicator.innerHTML = `
        <span>DocuMind is thinking</span>

        <div class="thinking-dots">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;

    chatMessages.appendChild(indicator);

    chatMessages.scrollTop = chatMessages.scrollHeight;

}


function removeThinkingIndicator() {

    const indicator = document.getElementById("thinking-indicator");

    if (indicator) {
        indicator.remove();
    }

}
// =========================================
// 7. SEND BUTTON
// =========================================

sendButton.addEventListener("click", sendMessage);


// =========================================
// 8. ENTER KEY SUPPORT
// =========================================

chatInput.addEventListener("keydown", (event) => {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        sendMessage();

    }

});


// =========================================
// 9. AUTO-RESIZE INPUT
// =========================================

chatInput.addEventListener("input", () => {

    chatInput.style.height = "auto";

    chatInput.style.height =
        Math.min(chatInput.scrollHeight, 120) + "px";

});


// =========================================
// 10. SUGGESTION CARDS
// =========================================

const suggestionCards = document.querySelectorAll(".suggestion-card");

suggestionCards.forEach((card) => {

    card.addEventListener("click", () => {

        const suggestion = card.querySelector("strong").textContent;

        const suggestions = {
            "Find information": "Find important information in my documents.",
            "Understand content": "Summarize the key information in my documents."
        };

        chatInput.value = suggestions[suggestion] || "";

        chatInput.focus();

    });

});
// =========================================
// WORKSPACE NAVIGATION
// =========================================

// NEW CHAT
newChatButton.addEventListener("click", () => {

    // Clear current conversation
    conversationHistory = [];
    chatMessages.innerHTML = "";

    // Restore welcome screen
    welcomeScreen.style.display = "";

    // Clear input
    chatInput.value = "";
    chatInput.style.height = "auto";

    // Update active navigation
    document.querySelectorAll(".nav-item").forEach(button => {
        button.classList.remove("active");
    });

    newChatButton.classList.add("active");

});


// MY DOCUMENTS
myDocumentsButton.addEventListener("click", () => {

    documentsSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

    // Update active navigation
    document.querySelectorAll(".nav-item").forEach(button => {
        button.classList.remove("active");
    });

    myDocumentsButton.classList.add("active");

});