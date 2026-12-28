
import { useEffect, useRef, useState } from "react";
import Markdown from "react-markdown";
import { conversationService } from "../../services/conversationService";
import {
  translationService,
  languages,
} from "../../services/translationService";

export default function ChatPopover({ selectedIdea, close }) {
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sending, setSending] = useState(false);

  const [sourceLanguage, setSourceLanguage] = useState("en");
  const [targetLanguage, setTargetLanguage] = useState("hi");

  const [translations, setTranslations] = useState({});
  const [visibleTranslations, setVisibleTranslations] = useState({});
  const [translating, setTranslating] = useState({});
  const [translationErrors, setTranslationErrors] = useState({});

  const [expandedMessages, setExpandedMessages] = useState({});

  const chatEndRef = useRef(null);
  const ideaId = selectedIdea?.id;

  const getCacheKey = (index) =>
    `${index}-${sourceLanguage}-${targetLanguage}`;

  const toggleReadMore = (index) => {
    setExpandedMessages((prev) => ({
      ...prev,
      [index]: !prev[index],
    }));
  };

  const getShortText = (text, limit = 350) => {
    if (!text || text.length <= limit) return text;
    return `${text.slice(0, limit)}...`;
  };

  useEffect(() => {
    if (!ideaId) return;

    let cancelled = false;

    const loadConversation = async () => {
      try {
        setLoading(true);
        setChatMessages([]);
        setTranslations({});
        setVisibleTranslations({});
        setTranslationErrors({});
        setTranslating({});
        setExpandedMessages({});

        const data = await conversationService.getConversation(ideaId);

        if (cancelled) return;

        setChatMessages(
          (data.history || []).map((message) => ({
            role: message.role,
            text: message.content,
          }))
        );
      } catch (error) {
        if (!cancelled) {
          console.error("Unable to load conversation:", error);
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    loadConversation();

    return () => {
      cancelled = true;
    };
  }, [ideaId]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chatMessages]);

  const handleTranslate = async (message, index) => {
    const cacheKey = getCacheKey(index);

    if (
      Object.prototype.hasOwnProperty.call(translations, cacheKey)
    ) {
      setVisibleTranslations((prev) => ({
        ...prev,
        [cacheKey]: !prev[cacheKey],
      }));
      return;
    }

    try {
      setTranslating((prev) => ({
        ...prev,
        [cacheKey]: true,
      }));

      setTranslationErrors((prev) => ({
        ...prev,
        [cacheKey]: "",
      }));

      const response = await translationService.translateMessage(
        message.text,
        sourceLanguage,
        targetLanguage
      );

      setTranslations((prev) => ({
        ...prev,
        [cacheKey]: response.translated_text,
      }));

      setVisibleTranslations((prev) => ({
        ...prev,
        [cacheKey]: true,
      }));
    } catch (error) {
      setTranslationErrors((prev) => ({
        ...prev,
        [cacheKey]: error.message || "Translation failed.",
      }));
    } finally {
      setTranslating((prev) => ({
        ...prev,
        [cacheKey]: false,
      }));
    }
  };

  const sendMessage = async (e) => {
    e.preventDefault();

    if (!chatInput.trim() || !ideaId || sending) return;

    const message = chatInput.trim();

    setChatInput("");

    setChatMessages((prev) => [
      ...prev,
      { role: "user", text: message },
    ]);

    try {
      setSending(true);

      const response = await conversationService.sendMessage({
        idea_id: ideaId,
        message,
      });

      setChatMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: response.reply,
        },
      ]);
    } catch (error) {
      console.error("Unable to send message:", error);

      setChatMessages((prev) => [
        ...prev,
        {
          role: "error",
          text: error.message || "Something went wrong.",
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  return (
    <section className="chat-popover">
      <div className="chat-popover-header">
        <div className="chat-agent-avatar">✦</div>

        <div className="chat-agent-info">
          <strong>
            {selectedIdea
              ? `Chat with ${selectedIdea.name}`
              : "Spinverse Assistant"}
          </strong>
          <span><i />Conversation workspace</span>
        </div>

        <button className="floating-close" onClick={close}>
          ×
        </button>
      </div>

      <div className="chat-translation-settings">
        <label>Translate message:</label>

        <select
          value={sourceLanguage}
          onChange={(e) => setSourceLanguage(e.target.value)}
        >
          {languages.map((language) => (
            <option key={language.code} value={language.code}>
              From {language.name}
            </option>
          ))}
        </select>

        <span>→</span>

        <select
          value={targetLanguage}
          onChange={(e) => setTargetLanguage(e.target.value)}
        >
          {languages.map((language) => (
            <option key={language.code} value={language.code}>
              To {language.name}
            </option>
          ))}
        </select>
      </div>

      <div className="chat-messages">
        {loading ? (
          <div className="chat-welcome">
            <p>Loading conversation...</p>
          </div>
        ) : chatMessages.length === 0 ? (
          <div className="chat-welcome">
            <div className="chat-welcome-icon">✦</div>
            <h4>Let's discuss your idea.</h4>
            <p>
              {selectedIdea
                ? `Ask questions about ${selectedIdea.type} and explore its requirements.`
                : "Select an idea to start discussing its requirements."}
            </p>
          </div>
        ) : (
          chatMessages.map((message, index) => {
            const cacheKey = getCacheKey(index);
            const isTranslating = translating[cacheKey];
            const isVisible = visibleTranslations[cacheKey];

            const displayText =
              isVisible && translations[cacheKey]
                ? translations[cacheKey]
                : message.text;

            const isLong = displayText?.length > 400;
            const isExpanded = expandedMessages[index];

            return (
              <div
                key={index}
                className={`chat-message ${message.role}`}
              >
                <Markdown>
                  {isLong && !isExpanded
                    ? getShortText(displayText)
                    : displayText}
                </Markdown>

                {isLong && (
                  <button
                    type="button"
                    className="translate-message-btn read-more-button"
                    onClick={() => toggleReadMore(index)}
                  >
                    {isExpanded ? "Read Less" : "Read More"}
                  </button>
                )}

                {["user", "assistant"].includes(message.role) && (
                  <span className="message-translation">
                    <button
                      type="button"
                      className="translate-message-btn"
                      onClick={() => handleTranslate(message, index)}
                      disabled={
                        isTranslating ||
                        sourceLanguage === targetLanguage
                      }
                    >
                      {isTranslating
                        ? "Translating..."
                        : isVisible
                          ? "Hide translation"
                          : "Translate"}
                    </button>

                    {translationErrors[cacheKey] && (
                      <p className="translation-error">
                        {translationErrors[cacheKey]}
                      </p>
                    )}
                  </span>
                )}
              </div>
            );
          })
        )}

        {sending && (
          <div className="chat-message assistant">
            Replying...
          </div>
        )}

        <div ref={chatEndRef} />
      </div>

      <form className="chat-input-area" onSubmit={sendMessage}>
        <input
          value={chatInput}
          onChange={(e) => setChatInput(e.target.value)}
          placeholder="Write a message..."
          disabled={!ideaId || loading || sending}
        />

        <button
          type="submit"
          disabled={!chatInput.trim() || !ideaId || loading || sending}
        >
          ➤
        </button>
      </form>

      <div className="chat-disclaimer">
        Spinverse AI · Conversation Agent
      </div>
    </section>
  );
}
