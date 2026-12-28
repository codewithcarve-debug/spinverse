import { useEffect, useRef, useState } from "react";

import { authService } from "./services/authService";
import { ideaService } from "./services/ideaService";
import { categoryService } from "./services/categoryService";

import Sidebar from "./components/layout/Sidebar";
import Header from "./components/layout/Header";
import Footer from "./components/common/Footer";
import Wheel from "./components/wheel/Wheel";
import SpinHistory from "./components/wheel/SpinHistory";
import CommunityPanel from "./components/community/CommunityPanel";
import SelectedIdeaPage from "./components/idea/SelectedIdeaPage";
import ExploreIdeasPage from "./components/idea/ExploreIdeasPage";
import AddIdeaModal from "./components/idea/AddIdeaModal";
import ChatPopover from "./components/chat/ChatPopover";
import WinnerModal from "./components/modals/WinnerModal";
import AuthModal from "./components/modals/AuthModal";

import "./App.css";
import ProjectHelpChatBoat from "./components/chat/ProjectHelpChatBoat";

// =================================
// LOCAL STORAGE HELPERS
// =================================

const STORAGE_KEYS = {
  categories: "spinverse-categories",
  history: "spin-history",
  selectedIdea: "selected-idea",
  activePage: "active-page",
  user: "spinverse-user",
  token: "spinverse-token",
};

const readJSON = (key, fallback) => {
  try {
    const value = localStorage.getItem(key);
    return value === null ? fallback : JSON.parse(value);
  } catch {
    return fallback;
  }
};

const writeJSON = (key, value) => {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch (error) {
    console.error(`Unable to save ${key}:`, error);
  }
};

const getInitialCategories = () => {
  const cached = readJSON(STORAGE_KEYS.categories, []);
  return Array.isArray(cached) ? cached : [];
};

const getInitialHistory = () => {
  const saved = readJSON(STORAGE_KEYS.history, []);
  return Array.isArray(saved) ? saved : [];
};

const getInitialSelectedIdea = () =>
  readJSON(STORAGE_KEYS.selectedIdea, null);

const getInitialPage = () => {
  const page = localStorage.getItem(STORAGE_KEYS.activePage);

  if (page === "selected" && getInitialSelectedIdea()) {
    return "selected";
  }

  return ["ideas", "wheel", "project_help"].includes(page) ? page : "wheel";
};

// =================================
// MAIN APP
// =================================

function App() {
  // =================================
  // CATEGORIES
  // =================================

  const [categories, setCategories] = useState(getInitialCategories);
  const [categoriesLoading, setCategoriesLoading] = useState(true);
  const [categoryError, setCategoryError] = useState("");

  const [newSpinItem, setNewSpinItem] = useState("");
  const [categoryAdding, setCategoryAdding] = useState(false);

  // All categories loaded from API/database
  const options = categories
    .map((item) => item?.category)
    .filter(
      (item) => typeof item === "string" && item.trim()
    );

  // Categories allowed on the spin wheel.
  // Actual wheel items will be taken from API-loaded categories.
  const spin_wheel_include_categoryies = [
    // AI & Emerging Technologies
    "AI Agent Dev",
    "AI Tool",
    "Gen AI",
    "RAG (Retrieval-Augmented Generation)",
    "Natural Language Processing (NLP)",
    "Machine Learning",
    "MCP (Model Context Protocol) Server",
    "Computer Use & Browser Agents",

    // Software & Application Development
    "Web App",
    "Mobile App",
    "SaaS",
    "Low-Code / No-Code Development",
    "Mini Project",
    "Game Dev",

    // Data & Analytics
    "Data Engineering",
    "Data Science & Analytics",
    "Business Intelligence (BI)",

    // Infrastructure, Security & Automation
    "DevOps & Cloud",
    "Cybersecurity",
    "Automation",

    // Emerging & Other Technologies
    "Digital Twins",
    "Blockchain & Web3",
    "Chatboat",
  ];

  // Only categories present in API response and allowlist
  // will be displayed on the wheel.
  const wheelOptions = options.filter((category) =>
    spin_wheel_include_categoryies.includes(category)
  );

  // =================================
  // WHEEL
  // =================================

  const [history, setHistory] = useState(getInitialHistory);
  const [rotation, setRotation] = useState(0);
  const [spinning, setSpinning] = useState(false);
  const [winner, setWinner] = useState(null);
  const [sound, setSound] = useState(true);
  const [showWheelSpin, setShowWheelSpin] = useState(true);

  // =================================
  // NAVIGATION
  // =================================

  const [selectedCategory, setSelectedCategory] = useState(null);
  const [selectedIdea, setSelectedIdea] = useState(
    getInitialSelectedIdea
  );
  const [activePage, setActivePage] = useState(getInitialPage);
  const [showHistory, setShowHistory] = useState(true);
  const [activeTab, setActiveTab] = useState("ai");

  // =================================
  // RANDOM IDEA SOURCE FILTER
  // =================================

  const [ideaSourceFilter, setIdeaSourceFilter] = useState("all");

  // =================================
  // CHAT
  // =================================

  const [chatOpen, setChatOpen] = useState(false);
  const [chatInput, setChatInput] = useState("");
  const [chatMessages, setChatMessages] = useState([]);

  // =================================
  // AUTHENTICATION
  // =================================

  const [authMode, setAuthMode] = useState(null);
  const [authUser, setAuthUser] = useState(() =>
    readJSON(STORAGE_KEYS.user, null)
  );
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");

  const [authForm, setAuthForm] = useState({
    username: "",
    first_name: "",
    last_name: "",
    email: "",
    password: "",
  });

  // =================================
  // COMMUNITY IDEAS
  // =================================

  const [userIdeas, setUserIdeas] = useState([]);
  const [ideasLoading, setIdeasLoading] = useState(true);

  // =================================
  // IDEA SUBMISSION
  // =================================

  const [showIdeaModal, setShowIdeaModal] = useState(false);
  const [ideaError, setIdeaError] = useState("");
  const [ideaLoading, setIdeaLoading] = useState(false);

  const [ideaForm, setIdeaForm] = useState({
    category: "",
    title: "",
    description: "",
  });

  // =================================
  // REFS
  // =================================

  const pendingWinner = useRef(null);
  const audioContext = useRef(null);
  const chatEndRef = useRef(null);

  // =================================
  // LOCAL STORAGE SYNC
  // =================================

  useEffect(() => {
    writeJSON(STORAGE_KEYS.categories, categories);
  }, [categories]);

  useEffect(() => {
    writeJSON(STORAGE_KEYS.history, history);
  }, [history]);

  useEffect(() => {
    writeJSON(STORAGE_KEYS.selectedIdea, selectedIdea);
  }, [selectedIdea]);

  useEffect(() => {
    localStorage.setItem(STORAGE_KEYS.activePage, activePage);
  }, [activePage]);

  // =================================
  // FORMAT IDEAS
  // =================================

  const formatIdeas = (ideas) =>
    ideas.map((idea) => {
      const firstName = idea.user?.first_name || "";
      const lastName = idea.user?.last_name || "";
      const username = idea.user?.username || "user";

      return {
        id: idea.id,
        userId: idea.user?.id || idea.user_id,
        name: `${firstName} ${lastName}`.trim() || username,
        username: `@${username.replace(/^@/, "")}`,
        avatar: `${firstName[0] || username[0] || "U"}${lastName[0] || ""}`.toUpperCase(),
        user_category: (idea.user?.category || "USER").toUpperCase(),
        type: idea.title,
        request: idea.description,
        category: idea.category,
        createdAt: idea.created_at,
        completed: idea.completed ?? false,
        source: "subscriber",
      };
    });

  // =================================
  // LOAD IDEAS API
  // =================================

  const loadIdeas = async () => {
    setIdeasLoading(true);

    try {
      const data = await ideaService.getIdeas();

      setUserIdeas(formatIdeas(Array.isArray(data) ? data : []));
    } catch (error) {
      console.error("Unable to load ideas:", error);
      setUserIdeas([]);
    } finally {
      setIdeasLoading(false);
    }
  };

  // =================================
  // LOAD CATEGORIES API
  // =================================

  const loadCategories = async (forceRefresh = false) => {
    setCategoryError("");

    // Check localStorage first
    if (!forceRefresh) {
      const cachedCategories = readJSON(
        STORAGE_KEYS.categories,
        null
      );

      // Valid non-empty cache: skip API
      if (
        Array.isArray(cachedCategories) &&
        cachedCategories.length > 0 &&
        cachedCategories.every(
          (item) =>
            item &&
            typeof item.id === "string" &&
            typeof item.category === "string"
        )
      ) {
        setCategories(cachedCategories);

        setSelectedCategory((previous) =>
          previous &&
            !cachedCategories.some(
              (item) => item.category === previous
            )
            ? null
            : previous
        );

        setCategoriesLoading(false);

        console.log("Categories loaded from localStorage.");
        return;
      }
    }

    // Call API if cache is missing, invalid or force refresh
    setCategoriesLoading(true);

    try {
      const data = await categoryService.getCategories();

      if (!Array.isArray(data)) {
        throw new Error("Invalid categories response.");
      }

      setCategories(data);

      setSelectedCategory((previous) =>
        previous &&
          !data.some(
            (item) => item.category === previous
          )
          ? null
          : previous
      );

      console.log("Categories loaded from API.");
    } catch (error) {
      console.error("Unable to load categories:", error);

      setCategoryError(
        error.message || "Unable to load categories."
      );
    } finally {
      setCategoriesLoading(false);
    }
  };

  // =================================
  // ADD CATEGORY API
  // =================================

  const addSpinItem = async (event) => {
    event.preventDefault();

    const categoryName = newSpinItem.trim();

    if (!categoryName || categoryAdding) return;

    const alreadyExists = categories.some(
      (item) =>
        item.category.toLowerCase() === categoryName.toLowerCase()
    );

    if (alreadyExists) {
      window.alert("This category already exists.");
      return;
    }

    setCategoryAdding(true);

    try {
      const response = await categoryService.createCategory({
        category: categoryName,
      });

      // Expected response: { id: "...", category: "..." }
      const newCategory = response?.category
        ? response
        : response?.data;

      if (!newCategory?.id || !newCategory?.category) {
        throw new Error(
          "Invalid category response from server."
        );
      }

      setCategories((previous) => [
        ...previous,
        newCategory,
      ]);

      setNewSpinItem("");

      console.log("Category added successfully.");
    } catch (error) {
      console.error("Category creation error:", error);

      window.alert(
        error.message || "Unable to add category."
      );
    } finally {
      setCategoryAdding(false);
    }
  };

  // =================================
  // INITIALIZE APP
  // =================================

  useEffect(() => {
    const initializeApp = async () => {
      await Promise.all([
        loadIdeas(),
        loadCategories(),
      ]);

      if (!localStorage.getItem(STORAGE_KEYS.token)) {
        setAuthUser(null);
        return;
      }

      try {
        const response = await authService.getProfile();
        const user = response?.user || response;

        setAuthUser(user);
        writeJSON(STORAGE_KEYS.user, user);
      } catch (error) {
        console.error("Session restore failed:", error);

        authService.logout();
        setAuthUser(null);
      }
    };

    initializeApp();
  }, []);

  // =================================
  // CHAT AUTO SCROLL
  // =================================

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [chatMessages]);

  // =================================
  // DELETE CATEGORY API
  // =================================

  const removeSpinItem = async (item) => {
    if (spinning || categoriesLoading || categoryAdding) return;

    const selected = categories.find(
      (category) => category.category === item
    );

    if (!selected) {
      window.alert("Category not found in database.");
      return;
    }

    if (options.length <= 2) {
      window.alert("At least two categories are required.");
      return;
    }

    const confirmed = window.confirm(
      `Are you sure you want to delete "${item}"?`
    );

    if (!confirmed) return;

    try {
      await categoryService.deleteCategory(selected.id);

      setCategories((previous) =>
        previous.filter(
          (category) => String(category.id) !== String(selected.id)
        )
      );

      if (selectedCategory === item) {
        setSelectedCategory(null);
        setSelectedIdea(null);
        setWinner(null);
        setShowWheelSpin(true);
        setActivePage("wheel");
        setChatOpen(false);
        setChatMessages([]);
      }

      pendingWinner.current = null;

      console.log("Category deleted successfully.");
    } catch (error) {
      console.error("Category deletion error:", error);
      window.alert(error.message || "Unable to delete category.");
    }
  };

  // =================================
  // AUTHENTICATION
  // =================================

  const handleAuthChange = ({ target: { name, value } }) => {
    setAuthForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const openAuth = (mode) => {
    setAuthMode(mode);
    setAuthError("");

    setAuthForm({
      username: "",
      first_name: "",
      last_name: "",
      email: "",
      password: "",
    });
  };

  const closeAuth = () => {
    if (authLoading) return;

    setAuthMode(null);
    setAuthError("");
  };

  const handleAuthSubmit = async (event) => {
    event.preventDefault();

    if (authLoading) return;

    setAuthLoading(true);
    setAuthError("");

    try {
      if (authMode === "register") {
        await authService.register({
          username: authForm.username,
          first_name: authForm.first_name,
          last_name: authForm.last_name,
          email: authForm.email,
          password: authForm.password,
        });
      }

      const response = await authService.login({
        email: authForm.email,
        password: authForm.password,
      });

      const user = response?.user;

      if (!user) {
        throw new Error(
          "User information was not returned by the server."
        );
      }

      setAuthUser(user);
      writeJSON(STORAGE_KEYS.user, user);
      setAuthMode(null);
    } catch (error) {
      console.error("Authentication error:", error);

      setAuthError(error.message || "Something went wrong.");
    } finally {
      setAuthLoading(false);
    }
  };

  const handleLogout = () => {
    authService.logout();

    setAuthUser(null);
    setAuthMode(null);
    setSelectedIdea(null);
    setActivePage("wheel");
    setChatOpen(false);
    setChatMessages([]);

    localStorage.removeItem(STORAGE_KEYS.selectedIdea);
    localStorage.removeItem(STORAGE_KEYS.activePage);
    localStorage.removeItem(STORAGE_KEYS.user);
  };

  // =================================
  // IDEA SUBMISSION
  // =================================

  const openIdeaModal = () => {
    if (
      !authUser ||
      !localStorage.getItem(STORAGE_KEYS.token)
    ) {
      openAuth("login");
      return;
    }

    setIdeaForm({
      category: selectedCategory || "",
      title: "",
      description: "",
    });

    setIdeaError("");
    setShowIdeaModal(true);
  };

  const closeIdeaModal = () => {
    if (ideaLoading) return;

    setShowIdeaModal(false);
    setIdeaError("");
  };

  const handleIdeaChange = ({ target: { name, value } }) => {
    setIdeaForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleIdeaSubmit = async (event) => {
    event.preventDefault();

    if (ideaLoading) return;

    const title = ideaForm.title.trim();
    const description = ideaForm.description.trim();

    if (!ideaForm.category || !title || !description) {
      setIdeaError("Please complete all fields.");
      return;
    }

    if (
      !authUser ||
      !localStorage.getItem(STORAGE_KEYS.token)
    ) {
      setShowIdeaModal(false);
      openAuth("login");
      return;
    }

    setIdeaLoading(true);
    setIdeaError("");

    try {
      const data = await ideaService.createIdea({
        category: ideaForm.category,
        title,
        description,
      });

      const newIdea = formatIdeas([data])[0];

      setUserIdeas((previous) => [
        newIdea,
        ...previous.filter((idea) => idea.id !== newIdea.id),
      ]);

      setSelectedCategory(null);
      setSelectedIdea(null);
      setActiveTab("subs");
      setActivePage("wheel");
      setShowIdeaModal(false);

      setIdeaForm({
        category: "",
        title: "",
        description: "",
      });
    } catch (error) {
      console.error("Idea submission error:", error);

      setIdeaError(
        error.message || "Unable to submit your idea."
      );
    } finally {
      setIdeaLoading(false);
    }
  };

  // =================================
  // SOUND
  // =================================

  const playSound = (frequency = 500, duration = 0.12) => {
    if (!sound) return;

    try {
      const AudioContextClass =
        window.AudioContext || window.webkitAudioContext;

      if (!AudioContextClass) return;

      if (!audioContext.current) {
        audioContext.current = new AudioContextClass();
      }

      const context = audioContext.current;

      if (context.state === "suspended") {
        context.resume();
      }

      const oscillator = context.createOscillator();
      const gain = context.createGain();

      oscillator.type = "sine";
      oscillator.frequency.value = frequency;

      gain.gain.setValueAtTime(0.12, context.currentTime);

      gain.gain.exponentialRampToValueAtTime(
        0.001,
        context.currentTime + duration
      );

      oscillator.connect(gain);
      gain.connect(context.destination);

      oscillator.start();
      oscillator.stop(context.currentTime + duration);
    } catch (error) {
      console.error("Audio error:", error);
    }
  };

  // =================================
  // SPIN WHEEL
  // =================================

  const spinWheel = () => {
    if (
      spinning ||
      wheelOptions.length < 2 ||
      categoriesLoading
    ) {
      return;
    }

    const winnerIndex = Math.floor(
      Math.random() * wheelOptions.length
    );

    const segmentAngle = 360 / wheelOptions.length;
    const segmentCenter = (winnerIndex + 0.5) * segmentAngle;

    const currentRotation =
      ((rotation % 360) + 360) % 360;

    const desiredRotation =
      (360 - segmentCenter) % 360;

    const extraRotation =
      360 * (5 + Math.floor(Math.random() * 3));

    const difference =
      (desiredRotation - currentRotation + 360) % 360;

    // Winner is selected from the exact same array
    // that is passed to the Wheel component.
    pendingWinner.current = wheelOptions[winnerIndex];

    setWinner(null);
    setSpinning(true);

    setRotation(
      rotation + extraRotation + difference
    );

    playSound(400, 0.3);
  };

  const handleSpinComplete = (event) => {
    if (
      event.propertyName !== "transform" ||
      !spinning ||
      !pendingWinner.current
    ) {
      return;
    }

    const selected = pendingWinner.current;

    setSpinning(false);
    setWinner(selected);
    setSelectedCategory(selected);
    setSelectedIdea(null);
    setActiveTab("ai");

    setHistory((previous) =>
      [
        {
          name: selected,
          date: new Date().toLocaleString(),
        },
        ...previous,
      ].slice(0, 20)
    );

    pendingWinner.current = null;

    playSound(850, 0.5);

    setShowWheelSpin(false);
  };

  // =================================
  // COMMUNITY & IDEAS
  // =================================

  const filteredRequests = userIdeas.filter(
    (idea) =>
      (!selectedCategory ||
        idea.category === selectedCategory) &&
      idea.user_category ===
      (activeTab === "ai" ? "AI" : "USER")
  );

  const aiCount = userIdeas.filter(
    (idea) =>
      (!selectedCategory ||
        idea.category === selectedCategory) &&
      idea.user_category === "AI"
  ).length;

  const subsCount = userIdeas.filter(
    (idea) =>
      (!selectedCategory ||
        idea.category === selectedCategory) &&
      idea.user_category === "USER"
  ).length;

  const switchTab = (tab) => {
    setActiveTab(tab);
    setSelectedIdea(null);
  };

  const selectIdea = (idea) => {
    setSelectedIdea(idea);
    setActivePage("selected");
    setChatOpen(false);
    setChatMessages([]);
  };

  // =================================
  // RANDOM IDEA SELECTION
  // =================================

  const selectRandomIdea = () => {
    const availableIdeas = userIdeas.filter(
      (idea) => {

        const matchesCategory = idea.category === selectedCategory;
        const matchesStatus = !idea.completed;

        const matchesSource = ideaSourceFilter === "all" ||
          (ideaSourceFilter === "ai" && idea.user_category === "AI") ||
          (ideaSourceFilter === "user" && idea.user_category === "USER");

        return (
          matchesCategory &&
          matchesStatus &&
          matchesSource
        );
      }
    );

    if (!availableIdeas.length) {
      const sourceLabel = ideaSourceFilter === "all" ? "ideas" : ideaSourceFilter === "ai" ? "AI ideas" : "user ideas";
      window.alert(
        `No incomplete ${sourceLabel} available in ${selectedCategory}.`
      );

      return;
    }

    const randomIndex = Math.floor(
      Math.random() * availableIdeas.length
    );

    selectIdea(availableIdeas[randomIndex]);
  };

  // =================================
  // MARK COMPLETED
  // =================================

  const handleMarkCompleted = async (idea) => {
    try {
      const updatedIdea = await ideaService.updateCompleted(
        idea.id,
        true
      );

      setSelectedIdea((previous) =>
        previous?.id === idea.id
          ? {
            ...previous,
            completed: updatedIdea.completed,
          }
          : previous
      );

      setUserIdeas((previous) =>
        previous.map((item) =>
          item.id === idea.id
            ? {
              ...item,
              completed: updatedIdea.completed,
            }
            : item
        )
      );
    } catch (error) {
      console.error(
        "Unable to mark idea as completed:",
        error
      );

      window.alert(
        error.message || "Unable to update idea."
      );
    }
  };

  // =================================
  // CHAT
  // =================================

  const sendChatMessage = (event) => {
    event.preventDefault();

    const message = chatInput.trim();

    if (!message) return;

    setChatMessages((previous) => [
      ...previous,
      {
        role: "user",
        text: message,
      },
    ]);

    setChatInput("");

    // Temporary response until Conversation API is connected.
    window.setTimeout(() => {
      setChatMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: "Thanks for sharing that. Let's discuss the requirements of this idea in more detail.",
        },
      ]);
    }, 600);
  };

  // =================================
  // RENDER
  // =================================

  return (
    <main className="workspace-app">
      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
        options={options}
        spinning={spinning}
        removeSpinItem={removeSpinItem}
        newSpinItem={newSpinItem}
        setNewSpinItem={setNewSpinItem}
        addSpinItem={addSpinItem}
        categoryAdding={categoryAdding}
        authUser={authUser}
        selectedIdea={selectedIdea}
        handleLogout={handleLogout}
        openAuth={openAuth}
      />

      <div className="workspace-main">
        <Header
          activePage={activePage}
          sound={sound}
          setSound={setSound}
          authUser={authUser}
          openAuth={openAuth}
        />

        {/* SPIN WHEEL */}

        {activePage === "wheel" && (
          <section className="workspace-content">
            <div className="workspace-intro">
              <div className="hero-tag">
                THE WHEEL OF POSSIBILITIES
              </div>

              <h2>
                Let the wheel <span>decide.</span>
              </h2>

              <p>
                Discover your next project and explore ideas from the community.
              </p>
            </div>

            <div className="workspace-grid">
              <section className="wheel-section workspace-wheel-panel">
                {categoriesLoading ? (
                  <div className="wheel-loading">
                    Loading categories...
                  </div>
                ) : categoryError && wheelOptions.length === 0 ? (
                  <div className="wheel-error">
                    <p>{categoryError}</p>

                    <button
                      onClick={() => loadCategories(true)}
                    >
                      Retry
                    </button>
                  </div>
                ) : wheelOptions.length < 2 ? (
                  <div className="wheel-loading">
                    {categoryError && <p>{categoryError}</p>}

                    At least two allowed categories are required to spin the wheel.

                    {categoryError && (
                      <button
                        onClick={() => loadCategories(true)}
                      >
                        Retry
                      </button>
                    )}
                  </div>
                ) : (
                  <>
                    {categoryError && (
                      <div className="wheel-error">
                        <p>{categoryError}</p>

                        <button
                          onClick={() => loadCategories(true)}
                        >
                          Retry
                        </button>
                      </div>
                    )}

                    {showWheelSpin ? (
                      <>
                        <div className="wheel-heading">
                          <div>
                            <h2>Your Destiny Wheel</h2>
                            <p>
                              {wheelOptions.length} available choices
                            </p>
                          </div>
                        </div>

                        <Wheel
                          options={wheelOptions}
                          rotation={rotation}
                          spinning={spinning}
                          onTransitionEnd={handleSpinComplete}
                        />

                        <div className="spin-actions">
                          <button
                            className="spin-button"
                            onClick={spinWheel}
                            disabled={
                              spinning ||
                              wheelOptions.length < 2 ||
                              categoriesLoading
                            }
                          >
                            <span>✦</span>

                            {spinning
                              ? "SPINNING..."
                              : "SPIN THE WHEEL"}

                            <span>✦</span>
                          </button>

                          <p className="spin-hint">
                            {spinning
                              ? "Your next project is being decided..."
                              : "Click the button and see where luck takes you."}
                          </p>
                        </div>
                      </>
                    ) : (
                      <div className="random-idea-section">
                        <div className="random-idea-content">
                          <span className="hero-tag">
                            YOUR CATEGORY
                          </span>

                          <h2>{selectedCategory}</h2>

                          <p>
                            Ready to discover a random project idea?
                          </p>

                          {/* IDEA SOURCE FILTER */}
                          <div className="idea-source-filter">
                            <label htmlFor="ideaSourceFilter">
                              Choose Idea Source
                            </label>
                            <select
                              id="ideaSourceFilter"
                              value={ideaSourceFilter}
                              onChange={(e) =>
                                setIdeaSourceFilter(e.target.value)
                              }
                              disabled={ideasLoading}
                            >
                              <option value="all">
                                All Ideas
                              </option>
                              <option value="ai">
                                AI Ideas
                              </option>
                              <option value="user">
                                User Ideas
                              </option>
                            </select>
                          </div>

                          <button
                            className="spin-button"
                            onClick={selectRandomIdea}
                            disabled={ideasLoading}
                          >
                            <span>✦</span>

                            {ideasLoading
                              ? "LOADING IDEAS..."
                              : "EXPLORE RANDOM IDEA"}

                            <span>✦</span>
                          </button>
                        </div>

                        <button
                          className="spin-again-button"
                          onClick={() => {
                            setShowWheelSpin(true);
                            setWinner(null);
                          }}
                        >
                          <i className="fa-solid fa-rotate-right" />
                          Spin Again
                        </button>
                      </div>
                    )}
                  </>
                )}
              </section>

              <aside className="sidebar workspace-community">
                <CommunityPanel
                  selectedCategory={selectedCategory}
                  activeTab={activeTab}
                  switchTab={switchTab}
                  authUser={authUser}
                  openIdeaModal={openIdeaModal}
                  aiCount={aiCount}
                  subsCount={subsCount}
                  ideasLoading={ideasLoading}
                  filteredRequests={filteredRequests}
                  showAllIdeas={() => setSelectedCategory(null)}
                  onViewAllIdeas={() => setActivePage("ideas")}
                  onSelectIdea={selectIdea}
                />

                <SpinHistory
                  history={history}
                  showHistory={showHistory}
                  setShowHistory={setShowHistory}
                  clearHistory={() => setHistory([])}
                />
              </aside>
            </div>
          </section>
        )}

        {/* EXPLORE IDEAS */}

        {activePage === "ideas" && (
          <ExploreIdeasPage
            ideas={userIdeas}
            onSelectIdea={selectIdea}
          />
        )}

        {/* SELECTED IDEA */}

        {activePage === "selected" && (
          <SelectedIdeaPage
            selectedIdea={selectedIdea}
            removeSelected={() => {
              setSelectedIdea(null);
              setActivePage("wheel");
              setChatOpen(false);
              setChatMessages([]);
            }}
            backToWheel={() => {
              setActivePage("wheel");
              setChatOpen(false);
            }}
            onMarkCompleted={handleMarkCompleted}
          />
        )}

        {/* PROJECT HELP */}

        {activePage === "project_help" && (
          <ProjectHelpChatBoat
            selectedIdea={selectedIdea}
          />
        )}

        <Footer />
      </div>

      {/* CHAT BUTTON */}

      {selectedIdea && activePage === "selected" && (
        <button
          className={`chat-fab ${chatOpen ? "chat-fab-active" : ""}`}
          onClick={() =>
            setChatOpen((previous) => !previous)
          }
          aria-label="Toggle chat"
        >
          {chatOpen ? "×" : "✦"}

          {!chatOpen && (
            <span className="chat-fab-dot" />
          )}
        </button>
      )}

      {/* CHAT WINDOW */}

      {chatOpen &&
        selectedIdea &&
        activePage === "selected" && (
          <ChatPopover
            selectedIdea={selectedIdea}
            chatMessages={chatMessages}
            chatInput={chatInput}
            setChatInput={setChatInput}
            sendChatMessage={sendChatMessage}
            chatEndRef={chatEndRef}
            close={() => setChatOpen(false)}
          />
        )}

      {/* ADD IDEA MODAL */}

      {showIdeaModal && (
        <AddIdeaModal
          options={options}
          ideaForm={ideaForm}
          onChange={handleIdeaChange}
          onSubmit={handleIdeaSubmit}
          onClose={closeIdeaModal}
          loading={ideaLoading}
          error={ideaError}
        />
      )}

      {/* WINNER MODAL */}

      {winner && (
        <WinnerModal
          winner={winner}
          close={() => setWinner(null)}
          spinAgain={() => {
            setWinner(null);
            window.setTimeout(spinWheel, 150);
          }}
        />
      )}

      {/* AUTH MODAL */}

      {authMode && (
        <AuthModal
          mode={authMode}
          form={authForm}
          onChange={handleAuthChange}
          onSubmit={handleAuthSubmit}
          onClose={closeAuth}
          onSwitch={() =>
            openAuth(
              authMode === "login" ? "register" : "login"
            )
          }
          loading={authLoading}
          error={authError}
        />
      )}
    </main>
  );
}

export default App;