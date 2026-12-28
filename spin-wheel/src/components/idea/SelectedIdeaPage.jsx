import { useEffect, useState } from "react";
import { ideaService } from "../../services/ideaService";

export default function SelectedIdeaPage({
  selectedIdea,
  removeSelected,
  backToWheel,
  onMarkCompleted,
}) {
  const formattedDate = selectedIdea?.createdAt
    ? new Date(`${selectedIdea.createdAt}Z`).toLocaleString("en-IN", {
        timeZone: "Asia/Kolkata",
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hour12: true,
      })
    : "";

  return (
    <section className="selected-idea-page">
      {selectedIdea ? (
        <>
          <div className="selected-page-heading">
            <div>
              <p>
                Explore the project and understand its requirements.
              </p>
            </div>

            <div className="selected-idea-actions">
              <button
                className="update-completed"
                onClick={() => onMarkCompleted?.(selectedIdea)}
                disabled={selectedIdea.completed}
              >
                {selectedIdea.completed
                  ? "Completed"
                  : "Mark as Completed"}
              </button>

              <button
                className="remove-from-selected"
                onClick={removeSelected}
              >
                <i className="fa-solid fa-trash"></i>
                {" "}Remove from Selected
              </button>

              <button
                className="back-to-wheel"
                onClick={backToWheel}
              >
                ← Back to Wheel
              </button>
            </div>
          </div>

          <div className="selected-idea-layout">
            <div className="selected-idea-main">
              <div className="selected-idea-profile">
                <div className="selected-user-avatar">
                  {selectedIdea.avatar ||
                    selectedIdea.name?.charAt(0) ||
                    "U"}
                </div>

                <div>
                  <h2>{selectedIdea.name}</h2>
                  <p>{selectedIdea.username}</p>
                </div>

                <span
                  className={`user-source ${selectedIdea.source || ""}`}
                >
                  {selectedIdea.user_category === "AI"
                    ? "AI USER"
                    : "SUBSCRIBER"}
                </span>
              </div>

              <div className="selected-idea-tags">
                <span>{formattedDate}</span>
                <span>{selectedIdea.category}</span>
              </div>

              <div className="selected-idea-description">
                <span className="window-eyebrow">
                  PROJECT REQUEST
                </span>

                <h1>{selectedIdea.type}</h1>

                <p>{selectedIdea.request}</p>
              </div>

              <div className="selected-idea-note">
                <span>✦</span>
                Start a conversation to understand the requirements
                of this idea. Click on the chat button.
              </div>
            </div>
          </div>
        </>
      ) : (
        <div className="selected-idea-empty">
          <div className="empty-icon">✧</div>

          <h2>No Idea Selected</h2>

          <p>
            Select an idea from the community to view its details here.
          </p>

          <button
            className="back-to-wheel"
            onClick={backToWheel}
          >
            Explore Ideas
          </button>
        </div>
      )}
    </section>
  );
}