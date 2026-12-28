
import { useState, useEffect } from "react";
import "./CommunityPanel.css";

const ITEMS_TO_SHOW = 5;

export default function CommunityPanel({
  selectedCategory,
  activeTab,
  switchTab,
  authUser,
  openIdeaModal,
  aiCount,
  subsCount,
  ideasLoading,
  filteredRequests,
  showAllIdeas,
  onViewAllIdeas,
}) {
  // console.log(filteredRequests);
  
  const visibleRequests = filteredRequests.slice(0, ITEMS_TO_SHOW);
  const hasMoreRequests = filteredRequests.length > ITEMS_TO_SHOW;
  

  return (
    <div className="panel community-panel">
      <div className="panel-heading">
        <div>
          <h3>Community Requests</h3>
          <p>
            {selectedCategory
              ? `Filtered by ${selectedCategory}`
              : "Explore ideas from the community"}
          </p>
        </div>

        {activeTab === "subs" && authUser && (
          <button
            className="add-idea-button"
            onClick={openIdeaModal}
          >
            + Add Idea
          </button>
        )}
      </div>

      {/* Community Tabs */}
      <div className="community-tabs">
        <button
          className={`community-tab ${activeTab === "ai" ? "active" : ""}`}
          onClick={() => switchTab("ai")}
        >
          <span className="tab-icon">✦</span>
          AI Users
          <span className="tab-count">{aiCount}</span>
        </button>

        <button
          className={`community-tab ${activeTab === "subs" ? "active" : ""}`}
          onClick={() => switchTab("subs")}
        >
          <span className="tab-icon">♧</span>
          Subscribers
          <span className="tab-count">
            {ideasLoading ? "..." : subsCount}
          </span>
        </button>
      </div>

      {/* Filter Bar */}
      <div className="idea-filter-bar">
        <span>
          {selectedCategory
            ? `Showing: ${selectedCategory}`
            : `Showing all ${activeTab === "ai" ? "AI Users" : "Subscriber"} ideas`}
        </span>

        {selectedCategory && (
          <button
            className="clear-filter-button"
            onClick={showAllIdeas}
          >
            Show All
          </button>
        )}
      </div>

      {/* Loading State */}
      {ideasLoading && activeTab === "subs" ? (
        <div className="empty-state">
          Loading community ideas...
        </div>
      ) : filteredRequests.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon">💡</div>
          No ideas found in this category yet.
          <p>Be the first to share an idea!</p>
        </div>
      ) : (
        <>
          {/* List Information */}
          <div className="community-list-info">
            Showing recent {Math.min(ITEMS_TO_SHOW, filteredRequests.length)} ideas
          </div>

          {/* Request List */}
          <div className="request-list">
            {visibleRequests.map((user) => (
              <article
                className="request-card"
                key={`${activeTab}-${user.id}`}
              >
                <div className="request-user">
                  <div className="user-avatar">
                    {user.avatar}
                  </div>

                  <div className="user-info">
                    <strong>{user.name}</strong>
                    <span>{user.username}</span>
                  </div>

                  <span className={`user-source ${activeTab}`}>
                    {activeTab === "ai" ? "AI USER" : "SUB"}
                  </span>
                </div>

                <div className="request-type">
                  {user.type}
                </div>

                <span className="request-category">
                  {user.category}
                </span>

                <p className="request-text">
                  {user.request}
                </p>
              </article>
            ))}
          </div>

          {/* Common View All */}
          {hasMoreRequests && (
            <div className="community-view-all">
              <button onClick={onViewAllIdeas}>
                View All Ideas →
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
