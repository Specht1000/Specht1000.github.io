
const projects = [
  {
    name: "PFE-SM4-Fault-Injection",
    cat: "embedded",
    desc: "Academic research on fault injection and cryptographic security, with a focus on the SM4 algorithm and embedded experimentation."
  },
  {
    name: "SpeakDroid",
    cat: "embedded",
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
    cat: "embedded",
    desc: "My latest processor-related project. Explore the repository for its design and implementation.",
    latest: true
  },
  {
    name: "Laboratorio-de-Processadores",
    title: "Laboratório de Processadores",
    cat: "embedded"
  },
  {
    name: "Least-Slack-Time-first",
    title: "Least Slack Time First (LST)",
    cat: "software"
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

// The case studies also supply concise, code-specific card descriptions.
projects.forEach(project => {
  const analysis = typeof projectAnalyses !== "undefined" ? projectAnalyses[project.name] : null;
  if (analysis) project.desc = analysis.summary;
});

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
      card.tabIndex = 0;
      card.setAttribute("role", "button");
      card.setAttribute("aria-haspopup", "dialog");
      card.setAttribute("aria-label", "Explore " + project.name);
      card.addEventListener("click", () => openProject(project));
      card.addEventListener("keydown", event => {
        if (event.target === card && (event.key === "Enter" || event.key === " ")) {
          event.preventDefault();
          openProject(project);
        }
      });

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
      title.textContent = project.title || project.name;

      const description = document.createElement("p");
      description.textContent = project.desc;

      const link = document.createElement("span");
      link.className = "card-action";
      link.textContent = "Explore project \u2192";
      card.append(top, title, description, link);
      grid.append(card);
    });
}

// Project category filters
document.querySelectorAll(".filter").forEach(button => {
  button.addEventListener("click", () => {
    document
      .querySelectorAll(".filter")
      .forEach(item => {
        item.classList.remove("active");
        item.setAttribute('aria-pressed', 'false');
      });

    button.classList.add("active");
    button.setAttribute('aria-pressed', 'true');

    render(button.dataset.filter);
  });
});

// Automatically update footer year
const yearElement = document.getElementById("year");

if (yearElement) {
  yearElement.textContent = new Date().getFullYear();
}

// Keep category totals in sync with the project catalog.
document.querySelectorAll('.filter').forEach(button => {
  const count = projects.filter(project => button.dataset.filter === 'all' || project.cat === button.dataset.filter).length;
  button.textContent = button.textContent.replace(/\s*\(\d+\)$/, '') + ` (${count})`;
  button.setAttribute('aria-pressed', button.classList.contains('active') ? 'true' : 'false');
});

// Initial rendering
render("all");
const dialog = document.createElement("dialog");
dialog.className = "project-dialog";
dialog.setAttribute("aria-labelledby", "detail-title");
dialog.innerHTML = '<div class="detail-toolbar"><span>PROJECT DETAILS</span><button type="button" class="detail-close" aria-label="Close project">Close ×</button></div><div class="detail-body"></div>';
document.body.append(dialog);
const detailBody = dialog.querySelector(".detail-body");
dialog.querySelector(".detail-close").addEventListener("click", () => dialog.close());
dialog.addEventListener("click", event => {
  if (event.target === dialog) {
    const bounds = dialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
  }
});
dialog.addEventListener("close", () => { document.body.classList.remove("dialog-open"); });

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function renderDocumentation(markdown, container, project, details) {
  let code = null;
  const base = `https://github.com/Specht1000/${encodeURIComponent(project.name)}/blob/${encodeURIComponent(details.branch || 'main')}/`;
  for (const line of markdown.split(/\r?\n/)) {
    if (/^\s*```/.test(line)) {
      if (code) { code = null; } else { const pre = element('pre'); code = element('code'); pre.append(code); container.append(pre); }
      continue;
    }
    if (code) { code.textContent += line + '\n'; continue; }
    if (!line.trim() || /^\s*(<[^>]+>|!\[|---+$|\*\*\*+$)/.test(line)) continue;
    const heading = line.match(/^(#{1,6})\s+(.+)/);
    const node = element(heading ? 'h' + Math.min(heading[1].length + 1, 6) : 'p');
    const content = heading ? heading[2] : line;
    const pattern = /!?\[([^\]]*)\]\(([^\s)]+)(?:\s+"[^"]*")?\)/g;
    let offset = 0;
    for (const match of content.matchAll(pattern)) {
      node.append(document.createTextNode(content.slice(offset, match.index).replace(/\*\*|__/g, '')));
      if (!match[0].startsWith('!')) {
        const anchor = element('a', match[1]);
        try {
          const url = new URL(match[2], base + (details.readmePath || '').split('/').slice(0, -1).join('/') + '/');
          if (['https:', 'http:'].includes(url.protocol)) { anchor.href = url.href; anchor.target = '_blank'; anchor.rel = 'noopener noreferrer'; }
        } catch {}
        node.append(anchor);
      }
      offset = match.index + match[0].length;
    }
    node.append(document.createTextNode(content.slice(offset).replace(/\*\*|__/g, '')));
    container.append(node);
  }
}

function openProject(project) {
  const details = typeof projectDetails !== 'undefined' ? projectDetails[project.name] || {} : {};
  const analysis = typeof projectAnalyses !== 'undefined' ? projectAnalyses[project.name] : null;
  detailBody.replaceChildren();
  detailBody.append(element('div', labels[project.cat], 'eyebrow'));
  const title = element('h2', project.title || project.name); title.id = 'detail-title';
  detailBody.append(title, element('p', analysis ? analysis.summary : (details.description || project.desc), 'detail-summary'));
  const tags = element('div', '', 'tags');
  (analysis ? analysis.stack : [details.language, ...(details.topics || [])]).filter(Boolean).forEach(tag => tags.append(element('span', tag, 'tag')));
  detailBody.append(tags);
  const repository = element('a', 'View source & files on GitHub ↗', 'btn primary');
  repository.href = 'https://github.com/Specht1000/' + encodeURIComponent(project.name);
  repository.target = '_blank'; repository.rel = 'noopener noreferrer';
  const actions = element('div', '', 'actions'); actions.append(repository); detailBody.append(actions);
  if (analysis) renderCaseStudy(analysis, project, details);
  detailBody.append(element('h3', 'Project images'));
  // Exclude dependency assets, logos and status icons: these do not illustrate the project.
  const images = (details.images || []).filter(path => !/managed_components|node_modules|vendor|led_|MEA_small|logo|icon/i.test(path));
  if (images.length) {
    const gallery = element('div', '', 'project-gallery');
    images.forEach(path => {
      const url = details.localImages && details.localImages[path]
        ? details.localImages[path]
        : `https://raw.githubusercontent.com/Specht1000/${encodeURIComponent(project.name)}/${encodeURIComponent(details.branch || 'main')}/${path.split('/').map(encodeURIComponent).join('/')}`;
      const figure = element('figure');
      const link = element('a'); link.href = url; link.target = '_blank'; link.rel = 'noopener noreferrer';
      const caption = path.split('/').pop().replace(/\.[^.]+$/, '').replace(/[_-]/g, ' ');
      const img = element('img'); img.src = url; img.alt = caption; img.loading = 'lazy';
      img.addEventListener('error', () => { const fallback = element('span', 'Image unavailable — open original'); link.replaceChildren(fallback); });
      link.append(img); figure.append(link, element('figcaption', caption)); gallery.append(figure);
    });
    detailBody.append(gallery);
  } else {
    detailBody.append(element('p', 'No project photos or screenshots have been published in this repository yet.', 'empty-images'));
  }
  if (details.readme) {
    const documentation = element('details', '', 'project-documentation original-readme');
    documentation.append(element('summary', 'Original repository README'));
    const readmeBody = element('div');
    renderDocumentation(details.readme, readmeBody, project, details);
    documentation.append(readmeBody);
    detailBody.append(documentation);
  }
  dialog.showModal();
  document.body.classList.add('dialog-open');
  dialog.scrollTop = 0;
  dialog.querySelector('.detail-close').focus();
}

function renderCaseStudy(analysis, project, details) {
  if (!analysis.reviewed) {
    detailBody.append(element('p', 'Documentation-based overview. Source files for this project were not included in the supplied archives.', 'review-note'));
  }

  const navigation = element('nav', '', 'case-navigation');
  navigation.setAttribute('aria-label', 'Project sections');
  const content = element('div', '', 'case-study');

  function addSection(label, index) {
    const section = element('section', '', 'case-section');
    section.id = 'case-section-' + index;
    section.append(element('h3', label));
    const jump = element('a', label);
    jump.href = '#' + section.id;
    jump.addEventListener('click', event => {
      event.preventDefault();
      section.scrollIntoView({ block: 'start' });
      section.tabIndex = -1;
      section.focus({ preventScroll: true });
    });
    navigation.append(jump);
    content.append(section);
    return section;
  }

  const workflow = addSection('How it works', 0);
  const steps = element('ol', '', 'project-flow');
  analysis.flow.forEach(step => steps.append(element('li', step)));
  workflow.append(steps);

  analysis.sections.forEach((item, index) => {
    const section = addSection(item.title, index + 1);
    item.paragraphs.forEach(paragraph => section.append(element('p', paragraph)));
  });

  const running = addSection('Setup and execution', analysis.sections.length + 1);
  running.append(element('p', analysis.run, 'execution-guide'));

  const status = addSection('Current state and limitations', analysis.sections.length + 2);
  const list = element('ul');
  analysis.limitations.forEach(limitation => list.append(element('li', limitation)));
  status.append(list);

  const sources = addSection(analysis.reviewed ? 'Source files reviewed' : 'Documentation source', analysis.sections.length + 3);
  sources.append(element('p', analysis.reviewed
    ? 'Explanation based on the supplied source archive. These links open the corresponding files on GitHub; the online version may have changed since the archive was created.'
    : 'Overview based on the existing README. Implementation details have not been source-verified in this review.', 'source-context'));
  const sourceList = element('ul', '', 'source-files');
  analysis.sourceFiles.forEach(source => {
    const item = element('li');
    const link = element('a', source.path);
    link.href = `https://github.com/Specht1000/${encodeURIComponent(project.name)}/blob/${encodeURIComponent(details.branch || 'main')}/${source.path.split('/').map(encodeURIComponent).join('/')}`;
    link.target = '_blank'; link.rel = 'noopener noreferrer';
    item.append(link); sourceList.append(item);
  });
  sources.append(sourceList);
  detailBody.append(navigation, content);
}
