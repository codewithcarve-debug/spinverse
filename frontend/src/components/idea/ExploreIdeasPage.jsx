
import { useMemo, useState, useEffect, useRef } from "react";
import "./ExploreIdeas.css";

const ITEMS_PER_PAGE = 10;

const getTitle = (idea) =>
    idea.title || idea.type || idea.idea_title || "Untitled Idea";

const getDescription = (idea) =>
    idea.description ||
    idea.request ||
    idea.idea_description ||
    "No description available.";

const getCreator = (idea) =>
    idea.username || idea.name || "Unknown";

const getSource = (idea) =>
    idea.user_category.toLowerCase() === "user"
        ? "subscriber"
        : "ai";

const getCategory = (idea) => idea.category || "Other";

export default function ExploreIdeasPage({ ideas = [], onSelectIdea }) {
    const [search, setSearch] = useState("");
    const [sourceFilter, setSourceFilter] = useState("all");
    const [categoryFilter, setCategoryFilter] = useState("all");
    const [statusFilter, setStatusFilter] = useState("all");
    const [currentPage, setCurrentPage] = useState(1);

    const firstIdeaRef = useRef(null);
    const shouldScrollRef = useRef(false);

    // Get unique categories
    const categories = useMemo(
        () => [...new Set(ideas.map(getCategory))].sort(),
        [ideas]
    );

    // Filter ideas based on search and filters
    const filteredIdeas = useMemo(() => {
        return ideas.filter((idea) => {
            const matchesSearch = [
                getTitle(idea),
                getDescription(idea),
                getCategory(idea),
                getCreator(idea),
            ]
                .join(" ")
                .toLowerCase()
                .includes(search.toLowerCase());

            const matchesSource =
                sourceFilter === "all" ||
                getSource(idea) === sourceFilter;

            const matchesCategory =
                categoryFilter === "all" ||
                getCategory(idea) === categoryFilter;

            const matchesStatus =
                statusFilter === "all" ||
                (statusFilter === "completed"
                    ? idea.completed === true
                    : idea.completed === false);

            return (
                matchesSearch &&
                matchesSource &&
                matchesCategory &&
                matchesStatus
            );
        });
    }, [
        ideas,
        search,
        sourceFilter,
        categoryFilter,
        statusFilter,
    ]);

    // Get ideas belonging to selected category
    const categoryIdeas = useMemo(() => {
        if (categoryFilter === "all") return [];

        return ideas.filter(
            (idea) => getCategory(idea) === categoryFilter
        );
    }, [ideas, categoryFilter]);

    // Choose a random idea from selected category
    const handleRandomIdea = () => {
        if (categoryIdeas.length === 0) return;

        const randomIndex = Math.floor(
            Math.random() * categoryIdeas.length
        );

        const randomIdea = categoryIdeas[randomIndex];

        onSelectIdea(randomIdea);
    };

    // Pagination calculations
    const totalPages = Math.ceil(
        filteredIdeas.length / ITEMS_PER_PAGE
    );

    const startIndex = (currentPage - 1) * ITEMS_PER_PAGE;
    const endIndex = startIndex + ITEMS_PER_PAGE;

    const paginatedIdeas = filteredIdeas.slice(
        startIndex,
        endIndex
    );

    const startItem =
        filteredIdeas.length === 0 ? 0 : startIndex + 1;

    const endItem = Math.min(
        endIndex,
        filteredIdeas.length
    );

    // Reset pagination when filters change
    useEffect(() => {
        setCurrentPage(1);
    }, [search, sourceFilter, categoryFilter, statusFilter]);

    // Keep page valid if ideas are removed
    useEffect(() => {
        setCurrentPage((page) =>
            Math.min(page, Math.max(totalPages, 1))
        );
    }, [totalPages]);

    // Scroll to first idea after pagination changes
    useEffect(() => {
        if (shouldScrollRef.current) {
            firstIdeaRef.current?.scrollIntoView({
                behavior: "smooth",
                block: "start",
            });

            shouldScrollRef.current = false;
        }
    }, [currentPage, paginatedIdeas]);

    const clearFilters = () => {
        setSearch("");
        setSourceFilter("all");
        setCategoryFilter("all");
        setStatusFilter("all");
        setCurrentPage(1);
    };

    const goToPage = (page) => {
        if (
            page >= 1 &&
            page <= totalPages &&
            page !== currentPage
        ) {
            shouldScrollRef.current = true;
            setCurrentPage(page);
        }
    };

    return (
        <main className="magazine-page">

            {/* Page Header */}
            <section className="magazine-heading">
                <div>
                    <span className="magazine-eyebrow">
                        SPINVERSE JOURNAL / PROJECT DISCOVERY
                    </span>

                    <h2>
                        Discover something
                        <span> worth building.</span>
                    </h2>

                    <p>
                        Explore ideas, discover opportunities and find your next project.
                    </p>
                </div>

                <div className="magazine-total">
                    <strong>
                        {filteredIdeas.length.toString().padStart(2, "0")}
                    </strong>
                    <span>IDEAS FOUND</span>
                </div>
            </section>

            {/* Search and Filters */}
            <section className="magazine-toolbar">

                <div className="magazine-search">
                    <span>⌕</span>

                    <input
                        type="text"
                        placeholder="Search ideas, categories or creators..."
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                    />
                </div>

                <div className="magazine-filters">

                    {/* Source Filter */}
                    <select
                        value={sourceFilter}
                        onChange={(e) => setSourceFilter(e.target.value)}
                    >
                        <option value="all">All Sources</option>
                        <option value="ai">AI Users</option>
                        <option value="subscriber">Subscribers</option>
                    </select>

                    {/* Status Filter */}
                    <select
                        value={statusFilter}
                        onChange={(e) => setStatusFilter(e.target.value)}
                    >
                        <option value="all">All Status</option>
                        <option value="completed">Completed</option>
                        <option value="pending">Not Completed</option>
                    </select>

                    {/* Category Filter */}
                    <select
                        value={categoryFilter}
                        onChange={(e) => setCategoryFilter(e.target.value)}
                    >
                        <option value="all">All Categories</option>

                        {categories.map((category) => (
                            <option key={category} value={category}>
                                {category}
                            </option>
                        ))}
                    </select>

                    {/* Random Idea Button */}
                    <button
                        className="magazine-random-button"
                        onClick={handleRandomIdea}
                        disabled={
                            categoryFilter === "all" ||
                            categoryIdeas.length === 0
                        }
                    >
                        ✳ Choose Random Idea
                    </button>

                </div>
            </section>

            {/* Ideas Collection */}
            {paginatedIdeas.length > 0 ? (
                <section className="magazine-latest">

                    <div className="magazine-section-heading">
                        <div>
                            <span className="magazine-eyebrow">
                                THE COLLECTION
                            </span>

                            <h3>Explore Ideas</h3>
                        </div>

                        <span className="magazine-result-count">
                            {startItem}-{endItem} OF {filteredIdeas.length} PROJECTS
                        </span>
                    </div>

                    <div className="magazine-idea-list">

                        {paginatedIdeas.map((idea, index) => (
                            <article
                                ref={index === 0 ? firstIdeaRef : null}
                                className="magazine-idea-row"
                                key={
                                    idea.id ||
                                    `${getTitle(idea)}-${startIndex + index}`
                                }
                            >

                                <span className="idea-number">
                                    {String(
                                        startIndex + index + 1
                                    ).padStart(2, "0")}
                                </span>

                                <div className="idea-main">
                                    <span className="idea-category">
                                        {getCategory(idea)}
                                    </span>

                                    <h4>{getTitle(idea)}</h4>

                                    <p>{getDescription(idea)}</p>
                                </div>

                                <div className="idea-meta">
                                    <span className="idea-creator">
                                        {getCreator(idea)}
                                    </span>

                                    <span className="idea-source">
                                        {getSource(idea) === "ai"
                                            ? "AI USER"
                                            : "SUBSCRIBER"}
                                    </span>
                                </div>

                                <button
                                    className="idea-button"
                                    onClick={() => onSelectIdea(idea)}
                                >
                                    Select Idea →
                                </button>

                            </article>
                        ))}

                    </div>

                    {/* Pagination */}
                    {totalPages > 1 && (
                        <div className="magazine-pagination">

                            <span className="pagination-info">
                                Showing {startItem}-{endItem} of {filteredIdeas.length}
                            </span>

                            <div className="pagination-controls">

                                <button
                                    className="pagination-button"
                                    disabled={currentPage === 1}
                                    onClick={() => goToPage(currentPage - 1)}
                                >
                                    ← Previous
                                </button>

                                {Array.from(
                                    { length: totalPages },
                                    (_, index) => index + 1
                                ).map((page) => (
                                    <button
                                        key={page}
                                        className={`pagination-page ${
                                            currentPage === page ? "active" : ""
                                        }`}
                                        onClick={() => goToPage(page)}
                                    >
                                        {page}
                                    </button>
                                ))}

                                <button
                                    className="pagination-button"
                                    disabled={currentPage === totalPages}
                                    onClick={() => goToPage(currentPage + 1)}
                                >
                                    Next →
                                </button>

                            </div>
                        </div>
                    )}

                </section>
            ) : (
                <div className="magazine-empty">
                    <span>✳</span>

                    <h3>No ideas found</h3>

                    <p>Try changing your search or filters.</p>

                    <button onClick={clearFilters}>
                        Clear Filters
                    </button>
                </div>
            )}

        </main>
    );
}
