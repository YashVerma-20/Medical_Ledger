document.addEventListener("DOMContentLoaded", () => {
  console.log("🤖 Chatbot script loaded and waiting for DOM...");

  const chatbotBtn = document.getElementById("chatbotBtn");
  const chatbotPopup = document.getElementById("chatbotPopup");
  const closeBtn = document.getElementById("closeChatbot");
  const sendBtn = document.getElementById("sendBtn");
  const userInput = document.getElementById("userInput");
  const chatBody = document.getElementById("chatBody");

  if (!chatbotBtn || !chatbotPopup || !closeBtn || !sendBtn || !userInput || !chatBody) {
    console.error("❌ Chatbot elements not found on page!");
    return;
  }

  console.log("✅ Chat elements found:", { chatbotBtn, chatbotPopup, closeBtn, sendBtn, userInput, chatBody });

  // Toggle popup
  chatbotBtn.addEventListener("click", () => {
    chatbotPopup.style.display = "flex";
    chatbotBtn.style.display = "none";
  });

  closeBtn.addEventListener("click", () => {
    chatbotPopup.style.display = "none";
    chatbotBtn.style.display = "block";
  });

  // Send message events
  sendBtn.addEventListener("click", sendMessage);
  userInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter") sendMessage();
  });

  // Main message sender
  async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    appendMessage(message, "user");
    userInput.value = "";

    // Typing indicator
    const typingDiv = appendMessage("Typing...", "bot", true);

    try {
      const response = await fetch("/chatbot", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ message }),
      });

      if (!response.ok) throw new Error(`HTTP error ${response.status}`);

      const data = await response.json();
      // remove typing indicator if present
      if (typingDiv && typingDiv.parentNode === chatBody) {
        chatBody.removeChild(typingDiv);
      }
      appendMessage(data.reply, "bot");
    } catch (error) {
      console.error("🚨 Chatbot fetch error:", error);
      if (typingDiv && typingDiv.parentNode === chatBody) {
        chatBody.removeChild(typingDiv);
      }
      appendMessage("⚠️ Sorry, I couldn’t reach the AI right now. Please try again.", "bot");
    }
  }

  // Append message bubbles
  function appendMessage(text, sender, isTemp = false) {
    const msgDiv = document.createElement("div");
    msgDiv.classList.add(sender === "user" ? "user-msg" : "bot-msg");
    msgDiv.textContent = text;
    chatBody.appendChild(msgDiv);
    chatBody.scrollTop = chatBody.scrollHeight;

    if (isTemp) return msgDiv;
    return null;
  }
});
