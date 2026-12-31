
import { useEffect, useState } from "react";
import {
    Sparkles,
    Shuffle,
    Layers,
    Hash,
    LoaderCircle,
    AlertCircle,
    RefreshCw,
    Copy,
    Check,
    CheckCircle,
} from "lucide-react";
import "../App.css";

const API_AGENT_BASE_URL = import.meta.env.VITE_AGENT_API_URL || "http://127.0.0.1:8000/agent";
const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

const MODES = [
    {
        id: "category-single",
        title: "Single Idea",
        description: "Generate one idea from a selected category.",
        icon: Sparkles,
    },
    {
        id: "category-multiple",
        title: "Multiple Ideas",
        description: "Generate multiple ideas from a selected category.",
        icon: Layers,
    },
    {
        id: "random-single",
        title: "Random Idea",
        description: "Discover one idea from a random category.",
        icon: Shuffle,
    },
    {
        id: "random-multiple",
        title: "Random Ideas",
        description: "Discover multiple ideas from random categories.",
        icon: Hash,
    },
];

const KINDS = [
    {
        value: "UNEXPLORED",
        label: "Unexplored",
    },
    {
        value: "REGULAR",
        label: "Regular",
    },
];

// Normalize both dictionary and array responses
const normalizeIdeas = (ideasData) => {
    if (Array.isArray(ideasData)) {
        return ideasData
            .map((item) => {
                if (!item || typeof item !== "object") {
                    return null;
                }

                if (item.idea && typeof item.idea === "object") {
                    return {
                        ...item.idea,
                        difficulty: item.difficulty || null,
                        user: item.user || null,
                    };
                }

                return {
                    ...item,
                    difficulty: item.difficulty || null,
                    user: item.user || null,
                };
            })
            .filter(Boolean);
    }

    if (ideasData && typeof ideasData === "object") {
        if (ideasData.idea && typeof ideasData.idea === "object") {
            return [
                {
                    ...ideasData.idea,
                    difficulty: ideasData.difficulty || null,
                    user: ideasData.user || null,
                },
            ];
        }

        return [ideasData];
    }

    return [];
};

function IdeaGenerateAgent() {
    const [mode, setMode] = useState("category-single");

    const [categories, setCategories] = useState([]);
    const [category, setCategory] = useState("");
    const [kind, setKind] = useState("UNEXPLORED");

    const [ideaNum, setIdeaNum] = useState(2);

    const [categoryLoading, setCategoryLoading] = useState(true);
    const [categoryError, setCategoryError] = useState("");

    const [loading, setLoading] = useState(false);
    const [results, setResults] = useState([]);
    const [error, setError] = useState("");

    const [copiedId, setCopiedId] = useState(null);
    const [success, setSuccess] = useState(false);

    // Fetch categories from backend
    useEffect(() => {
        const fetchCategories = async () => {
            try {
                setCategoryLoading(true);
                setCategoryError("");

                const response = await fetch(`${API_URL}/categories`);
                console.log(response);
                

                if (!response.ok) {
                    throw new Error("Unable to fetch categories.");
                }

                const data = await response.json();

                const categoryList = Array.isArray(data)
                    ? data
                    : data.categories || [];

                setCategories(categoryList);

                if (categoryList.length > 0) {
                    setCategory(categoryList[0].category);
                } else {
                    setCategoryError("No categories found.");
                }
            } catch (err) {
                setCategoryError(
                    err.message || "Something went wrong."
                );
            } finally {
                setCategoryLoading(false);
            }
        };

        fetchCategories();
    }, []);

    const isCategoryMode =
        mode === "category-single" ||
        mode === "category-multiple";

    const isMultipleMode =
        mode === "category-multiple" ||
        mode === "random-multiple";

    // Generate ideas
    const generateIdeas = async () => {
        try {
            setLoading(true);
            setError("");
            setSuccess(false);
            setResults([]);
            setCopiedId(null);

            let url = "";
            let method = "GET";
            let body;

            switch (mode) {
                case "category-single":
                    url = `${API_AGENT_BASE_URL}/api/idea-generator`; // this url is ok
                    method = "POST";

                    body = {
                        category,
                        kind,
                    };
                    break;

                case "category-multiple":
                    url = `${API_AGENT_BASE_URL}/api/idea-generator/how-many`; // this url is ok
                    method = "POST";

                    body = {
                        category,
                        kind,
                        how_many: ideaNum,
                    };
                    break;

                case "random-single":
                    url = `${API_AGENT_BASE_URL}/api/idea-generator/random`;
                    method = "GET";
                    break;

                case "random-multiple":
                    url = `${API_AGENT_BASE_URL}/api/idea-generator/random/how-many?idea_num=${ideaNum}`;
                    method = "POST";
                    break;

                default:
                    throw new Error(
                        "Please select a valid generation mode."
                    );
            }

            const response = await fetch(url, {
                method,
                headers: {
                    "Content-Type": "application/json",
                },
                ...(body && {
                    body: JSON.stringify(body),
                }),
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail ||
                    data.message ||
                    "Failed to generate ideas."
                );
            }

            // Handle dictionary or array response
            const generatedIdeas = normalizeIdeas(data.ideas);

            if (generatedIdeas.length === 0) {
                throw new Error(
                    "No ideas were generated. Please try again."
                );
            }

            setResults(generatedIdeas);
            setSuccess(true);

            // Reset inputs after successful generation
            setCategory("");
            setKind("UNEXPLORED");
            setIdeaNum(5);

        } catch (err) {
            setError(
                typeof err.message === "string"
                    ? err.message
                    : "Something went wrong."
            );
        } finally {
            setLoading(false);
        }
    };

    // Change generation mode
    const handleModeChange = (selectedMode) => {
        setMode(selectedMode);
        setResults([]);
        setError("");
        setSuccess(false);
        setCopiedId(null);
    };

    // Copy generated idea
    const handleCopy = async (idea, index) => {
        const text = `${idea.title || "Untitled Idea"}\n\n${idea.description || "No description available."
            }`;

        try {
            await navigator.clipboard.writeText(text);

            setCopiedId(index);

            setTimeout(() => {
                setCopiedId(null);
            }, 1500);
        } catch {
            setError("Unable to copy idea.");
        }
    };

    return (
        <div className="idea-generate-page">

            {/* Hero Section */}
            <section className="agent-hero">
                <div className="hero-content">
                    <div className="hero-tag">
                        <Sparkles size={14} />
                        <span>AI POWERED AGENT</span>
                    </div>

                    <h1>
                        Turn your ideas into <span>possibilities.</span>
                    </h1>

                    <p>
                        Discover your next project with AI. Choose how you want to
                        generate ideas and let the agent do the rest.
                    </p>
                </div>
            </section>

            {/* Generation Modes */}
            <section className="generation-section">
                <div className="section-heading">
                    <div>
                        <h2>Choose Generation Mode</h2>
                        <p>
                            Select how you want the agent to generate ideas.
                        </p>
                    </div>
                </div>

                <div className="mode-grid">
                    {MODES.map((item) => {
                        const Icon = item.icon;
                        const isActive = mode === item.id;

                        return (
                            <button
                                type="button"
                                key={item.id}
                                className={`mode-card ${isActive ? "active" : ""}`}
                                onClick={() => handleModeChange(item.id)}
                            >
                                <div className="mode-icon">
                                    <Icon size={21} />
                                </div>

                                <div className="mode-info">
                                    <h3>{item.title}</h3>
                                    <p>{item.description}</p>
                                </div>

                                <div className="mode-radio">
                                    {isActive && <span />}
                                </div>
                            </button>
                        );
                    })}
                </div>
            </section>

            {/* Configuration */}
            <section className="configuration-section">
                <div className="section-heading">
                    <div>
                        <h2>Configure Generation</h2>
                        <p>
                            Customize your idea generation settings.
                        </p>
                    </div>
                </div>

                <div className="configuration-card">

                    {/* Category */}
                    {isCategoryMode && (
                        <div className="config-field">
                            <label htmlFor="category">
                                Project Category
                            </label>

                            <select
                                id="category"
                                value={category}
                                onChange={(e) => setCategory(e.target.value)}
                                disabled={
                                    categoryLoading ||
                                    categories.length === 0
                                }
                            >
                                <option value="">Select a category</option>

                                {categories.map((item) => (
                                    <option
                                        key={item.id}
                                        value={item.category}
                                    >
                                        {item.category}
                                    </option>
                                ))}
                            </select>

                            {categoryError && (
                                <p className="field-error">
                                    {categoryError}
                                </p>
                            )}
                        </div>
                    )}

                    {/* Idea Kind */}
                    {isCategoryMode && (
                        <div className="config-field">
                            <label htmlFor="kind">
                                Idea Generation Type
                            </label>

                            <select
                                id="kind"
                                value={kind}
                                onChange={(e) => setKind(e.target.value)}
                            >
                                {KINDS.map((item) => (
                                    <option
                                        key={item.value}
                                        value={item.value}
                                    >
                                        {item.label}
                                    </option>
                                ))}
                            </select>
                        </div>
                    )}

                    {/* Number of Ideas */}
                    {isMultipleMode && (
                        <div className="config-field">
                            <label htmlFor="ideaNum">
                                Number of Ideas
                            </label>

                            <select
                                id="ideaNum"
                                value={ideaNum}
                                onChange={(e) => setIdeaNum(Number(e.target.value))}
                            >
                                {Array.from({ length: 10 }, (_, index) => index + 1).map(
                                    (number) => (
                                        <option key={number} value={number}>
                                            {number} {number === 1 ? "Idea" : "Ideas"}
                                        </option>
                                    )
                                )}
                            </select>

                            <span className="field-hint">
                                Select how many ideas you want to generate (maximum 10).
                            </span>
                        </div>
                    )}

                    {/* Generate Button */}
                    <button
                        type="button"
                        className="generate-btn"
                        onClick={generateIdeas}
                        disabled={
                            loading ||
                            (isCategoryMode &&
                                (!category || categoryLoading)) ||
                            (isMultipleMode && (ideaNum < 1 || ideaNum > 10))
                        }
                    >
                        {loading ? (
                            <>
                                <LoaderCircle
                                    className="spin-icon"
                                    size={18}
                                />
                                Generating Ideas...
                            </>
                        ) : (
                            <>
                                <Sparkles size={18} />
                                Generate Ideas
                            </>
                        )}
                    </button>
                </div>
            </section>

            {/* Success Message */}
            {success && (
                <div className="success-message" role="alert">
                    <CheckCircle size={18} />
                    <span>Ideas generated successfully!</span>
                </div>
            )}

            {/* Error */}
            {error && (
                <div className="api-error">
                    <AlertCircle size={18} />

                    <span>{error}</span>

                    <button
                        type="button"
                        onClick={() => setError("")}
                        aria-label="Dismiss error"
                    >
                        ×
                    </button>
                </div>
            )}

            {/* Results */}
            {results.length > 0 && (
                <section className="results-section">
                    <div className="section-heading results-heading">
                        <div>
                            <h2>Generated Ideas</h2>

                            <p>
                                Your agent generated {results.length}{" "}
                                {results.length === 1 ? "idea" : "ideas"}.
                            </p>
                        </div>

                        <button
                            type="button"
                            className="regenerate-btn"
                            onClick={generateIdeas}
                            disabled={loading}
                        >
                            <RefreshCw size={15} />
                            Regenerate
                        </button>
                    </div>

                    <div className="results-grid">
                        {results.map((idea, index) => (
                            <article
                                className="result-card"
                                key={idea.id || index}
                            >
                                <div className="result-card-top">
                                    <span className="result-number">
                                        IDEA {String(index + 1).padStart(2, "0")}
                                    </span>

                                    <button
                                        type="button"
                                        className="copy-btn"
                                        onClick={() => handleCopy(idea, index)}
                                        title="Copy idea"
                                    >
                                        {copiedId === index ? (
                                            <Check size={16} />
                                        ) : (
                                            <Copy size={16} />
                                        )}
                                    </button>
                                </div>

                                <h3>
                                    {idea.title || "Untitled Idea"}
                                </h3>

                                <p>
                                    {idea.description ||
                                        "No description available."}
                                </p>

                                <div className="result-category">
                                    {idea.category ||
                                        "Random Category"}
                                </div>

                                {/* Difficulty Details */}
                                {idea.difficulty && (
                                    <div className="result-difficulty">
                                        <div>
                                            <strong>Difficulty:</strong>{" "}
                                            {idea.difficulty.difficulty_level || "N/A"}
                                        </div>

                                        <div>
                                            <strong>Score:</strong>{" "}
                                            {idea.difficulty.difficulty_score ?? "N/A"}
                                        </div>

                                        {idea.difficulty.difficulty_reason && (
                                            <p className="difficulty-reason">
                                                {idea.difficulty.difficulty_reason}
                                            </p>
                                        )}
                                    </div>
                                )}
                            </article>
                        ))}
                    </div>
                </section>
            )}
        </div>
    );
}

export default IdeaGenerateAgent;
