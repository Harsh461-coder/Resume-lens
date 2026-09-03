const dashboard = document.getElementById("dashboard");
const loadingNote = document.getElementById("loadingNote");
const resumeName = document.getElementById("resumeName");
const scoreValue = document.getElementById("scoreValue");
const scoreMessage = document.getElementById("scoreMessage");
const verdictBadge = document.getElementById("verdictBadge");
const matchedSkillsEl = document.getElementById("matchedSkills");
const missingSkillsEl = document.getElementById("missingSkills");
const qualityRows = document.getElementById("qualityRows");
const suggestionsList = document.getElementById("suggestionsList");
const downloadReportBtn = document.getElementById("downloadReportBtn");

function scoreMessageFor(score) {
  if (score >= 80) return "Great match — you're nearly there!";
  if (score >= 50) return "Decent match — a few gaps to close.";
  return "Low match — consider revising your resume for this role.";
}

function verdictClassFor(score) {
  if (score >= 80) return "good";
  if (score >= 50) return "mid";
  return "low";
}

// A small helper so a "found it" check and a "missing it" check render
// the same way (icon + label), just with different colors.
function qualityRow(passed, labelIfTrue, labelIfFalse) {
  const icon = passed ? "fa-circle-check" : "fa-circle-xmark";
  const cls = passed ? "pass" : "fail";
  const label = passed ? labelIfTrue : labelIfFalse;
  return `<div class="quality-row ${cls}"><i class="fas ${icon}"></i> ${label}</div>`;
}

function renderQualityChecks(qc) {
  if (!qc || Object.keys(qc).length === 0) {
    qualityRows.innerHTML = "";
    return;
  }

  const rows = [];
  const contact = qc.contact_info || {};

  rows.push(qualityRow(contact.has_email, "Email address found", "No email address found"));
  rows.push(qualityRow(contact.has_phone, "Phone number found", "No phone number found"));
  rows.push(qualityRow(
    qc.has_quantifiable_achievements,
    "Includes measurable achievements",
    "No measurable achievements (numbers/%) found"
  ));

  if (qc.word_count) {
    rows.push(`<div class="quality-row info"><i class="fas fa-file-word"></i> ${qc.word_count} words${qc.length_check ? " — " + qc.length_check.message : ""}</div>`);
  }

  const titleMatch = qc.job_title_match || {};
  if (titleMatch.target_title) {
    const passed = titleMatch.found_in_resume;
    rows.push(qualityRow(
      passed,
      `Mentions the target role ("${titleMatch.target_title}")`,
      `Doesn't mention the target role ("${titleMatch.target_title}")`
    ));
  }

  qualityRows.innerHTML = rows.join("");
}

function renderResult(result) {
  resumeName.textContent = result.resume_filename || "Your Resume";
  scoreValue.textContent = Math.round(result.match_score);
  scoreMessage.textContent = scoreMessageFor(result.match_score);

  if (result.verdict) {
    verdictBadge.textContent = result.verdict;
    verdictBadge.className = "verdict-badge " + verdictClassFor(result.match_score);
  }

  const scoreBreakdown = document.getElementById("scoreBreakdown");
  if (scoreBreakdown && result.quality_checks && result.quality_checks.keyword_match_score !== undefined) {
    const keywordPart = Math.round(result.quality_checks.keyword_match_score);
    const qualityPart = Math.round(result.quality_checks.quality_score);
    scoreBreakdown.textContent = `Keyword match: ${keywordPart}%  ·  Resume quality: ${qualityPart}%`;
  }

  if (result.id) {
    downloadReportBtn.href = `/report/${result.id}`;
    downloadReportBtn.style.display = "inline-flex";
  }

  matchedSkillsEl.innerHTML = "";
  (result.matched_skills || []).forEach((skill) => {
    const tag = document.createElement("span");
    tag.className = "tag";
    tag.textContent = skill;
    matchedSkillsEl.appendChild(tag);
  });
  if ((result.matched_skills || []).length === 0) {
    matchedSkillsEl.innerHTML = '<span class="tag">No matching skills found</span>';
  }

  missingSkillsEl.innerHTML = "";
  (result.missing_skills || []).forEach((skill) => {
    const tag = document.createElement("span");
    tag.className = "tag missing";
    tag.textContent = skill;
    missingSkillsEl.appendChild(tag);
  });
  if ((result.missing_skills || []).length === 0) {
    missingSkillsEl.innerHTML = '<span class="tag">No obvious gaps found</span>';
  }

  suggestionsList.innerHTML = "";
  (result.suggestions || []).forEach((suggestion) => {
    const li = document.createElement("li");
    li.textContent = suggestion;
    suggestionsList.appendChild(li);
  });

  renderQualityChecks(result.quality_checks);

  loadingNote.style.display = "none";
  dashboard.classList.add("visible");
}

const stored = sessionStorage.getItem("analysisResult");

if (stored) {
  try {
    renderResult(JSON.parse(stored));
  } catch (err) {
    loadingNote.textContent = "Couldn't load your results. Please analyze your resume again.";
  }
} else {
  loadingNote.textContent = "No analysis found. Please upload a resume first.";
}
