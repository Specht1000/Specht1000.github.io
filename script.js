
const projects = [
  {
    name: "PFE-SM4-Fault-Injection",
    cat: "embedded",
    desc: "Academic research on fault injection and cryptographic security, with a focus on the SM4 algorithm and embedded experimentation."
  },
  {
    name: "SpeakDroid",
    cat: "software",
    desc: "Software project. Explore the repository for its implementation and documentation."
  },
  {
    name: "ECG-Intelligent-Arrhythmia-Monitor",
    cat: "embedded",
    desc: "Embedded ECG monitoring and arrhythmia analysis project, combining biomedical signal acquisition and processing."
  },
  {
    name: "Palettiseur-System",
    cat: "embedded",
    desc: "Engineering project focused on a palletizing system. See the repository for implementation details."
  },
  {
    name: "POO-RPG",
    cat: "software",
    desc: "Role-playing game programming project focused on object-oriented software design."
  },
  {
    name: "Digicode",
    cat: "embedded",
    desc: "Digital access-code system project. See the repository for technical details."
  },
  {
    name: "Sistemas-Embarcados",
    cat: "embedded",
    desc: "Collection of embedded systems coursework and programming exercises."
  },
  {
    name: "Gerenciamento-de-Memoria-PSB",
    cat: "software",
    desc: "Systems programming project involving memory management in C."
  },
  {
    name: "Crossword-AI",
    cat: "ai",
    desc: "Artificial intelligence project involving crossword puzzles."
  },
  {
    name: "Processadores",
    cat: "software",
    desc: "My latest processor-related project. Explore the repository for its design and implementation.",
    latest: true
  },
  {
    name: "Sistema-de-Apostas",
    cat: "software",
    desc: "Betting-system software project developed for programming practice."
  },
  {
    name: "TF_Redes",
    cat: "ai",
    desc: "Computer networking course project. See the repository for the implementation."
  },
  {
    name: "Tabela-do-Brasileirao-2021",
    cat: "other",
    desc: "C++ application for processing football league standings and structured data."
  }
];

const labels = {
  embedded: "Embedded & Hardware",
  software: "Software Engineering",
  ai: "AI & Networking",
  other: "Other Projects"
};

const grid = document.getElementById("project-grid");

function render(filter) {
  if (!grid) return;

  grid.replaceChildren();

  projects
    .filter(project => filter === "all" || project.cat === filter)
    .forEach(project => {
      const card = document.createElement("article");
      card.className = "card";

      const top = document.createElement("div");
      top.className = "top";

      const category = document.createElement("span");
      category.className = "category";
      category.textContent = labels[project.cat];

      top.append(category);

      if (project.latest) {
        const badge = document.createElement("span");
        badge.className = "latest";
        badge.textContent = "LATEST";
        top.append(badge);
      }

      const title = document.createElement("h3");
      title.textContent = project.name;

      const description = document.createElement("p");
      description.textContent = project.desc;

      const link = document.createElement("a");
      link.href =
        "https://github.com/Specht1000/" +
        encodeURIComponent(project.name);

      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = "View on GitHub ↗";

      card.append(top, title, description, link);
      grid.append(card);
    });
}

// Project category filters
document.querySelectorAll(".filter").forEach(button => {
  button.addEventListener("click", () => {
    document
      .querySelectorAll(".filter")
      .forEach(item => item.classList.remove("active"));

    button.classList.add("active");

    render(button.dataset.filter);
  });
});

// Automatically update footer year
const yearElement = document.getElementById("year");

if (yearElement) {
  yearElement.textContent = new Date().getFullYear();
}

// Initial rendering
render("all");
