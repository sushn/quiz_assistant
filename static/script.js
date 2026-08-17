const form = document.getElementById("quiz-form");
const sourceRadios = document.querySelectorAll('input[name="source"]');
const uploadGroup = document.getElementById("upload-group");
const fileInput = document.getElementById("file-input");
const submitBtn = document.getElementById("submit-btn");
const statusEl = document.getElementById("status");

const summaryCard = document.getElementById("summary-card");
const summaryList = document.getElementById("summary-list");

const quizCard = document.getElementById("quiz-card");
const quizList = document.getElementById("quiz-list");
const checkBtn = document.getElementById("check-btn");
const scoreEl = document.getElementById("score");

let currentQuestions = [];

sourceRadios.forEach((radio) => {
  radio.addEventListener("change", () => {
    const isUpload = document.querySelector('input[name="source"]:checked').value === "upload";
    uploadGroup.hidden = !isUpload;
  });
});

function setStatus(message, isError = false) {
  statusEl.hidden = !message;
  statusEl.textContent = message || "";
  statusEl.classList.toggle("error", isError);
}

function resetResults() {
  summaryCard.hidden = true;
  quizCard.hidden = true;
  summaryList.innerHTML = "";
  quizList.innerHTML = "";
  scoreEl.hidden = true;
  currentQuestions = [];
}

function renderSummary(bullets) {
  summaryList.innerHTML = "";
  bullets.forEach((point) => {
    const li = document.createElement("li");
    li.textContent = point;
    summaryList.appendChild(li);
  });
  summaryCard.hidden = bullets.length === 0;
}

function renderQuiz(questions) {
  currentQuestions = questions;
  quizList.innerHTML = "";

  questions.forEach((q, qIndex) => {
    const block = document.createElement("div");
    block.className = "question-block";
    block.dataset.index = String(qIndex);

    const qText = document.createElement("div");
    qText.className = "question-text";
    qText.textContent = `${qIndex + 1}. ${q.question}`;
    block.appendChild(qText);

    q.options.forEach((option, oIndex) => {
      const row = document.createElement("label");
      row.className = "option-row";
      row.dataset.option = option;

      const input = document.createElement("input");
      input.type = "radio";
      input.name = `question-${qIndex}`;
      input.value = option;

      const span = document.createElement("span");
      span.textContent = option;

      row.appendChild(input);
      row.appendChild(span);
      block.appendChild(row);
    });

    const explanation = document.createElement("div");
    explanation.className = "explanation";
    explanation.hidden = true;
    explanation.textContent = q.explanation || "";
    block.appendChild(explanation);

    quizList.appendChild(block);
  });

  quizCard.hidden = questions.length === 0;
  scoreEl.hidden = true;
}

checkBtn.addEventListener("click", () => {
  let correctCount = 0;

  currentQuestions.forEach((q, qIndex) => {
    const block = quizList.querySelector(`.question-block[data-index="${qIndex}"]`);
    const selected = block.querySelector(`input[name="question-${qIndex}"]:checked`);
    const rows = block.querySelectorAll(".option-row");

    rows.forEach((row) => {
      const isCorrectOption = row.dataset.option === q.correct_option;
      const isSelected = selected && row.dataset.option === selected.value;

      if (isCorrectOption) {
        row.classList.add("correct");
      } else if (isSelected) {
        row.classList.add("incorrect");
      }
    });

    if (selected && selected.value === q.correct_option) {
      correctCount += 1;
    }

    const explanation = block.querySelector(".explanation");
    explanation.hidden = false;
  });

  scoreEl.hidden = false;
  scoreEl.textContent = `Score: ${correctCount} / ${currentQuestions.length}`;
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  resetResults();

  const source = document.querySelector('input[name="source"]:checked').value;
  const numQuestions = document.getElementById("num-questions").value;

  if (source === "upload" && (!fileInput.files || fileInput.files.length === 0)) {
    setStatus("Please choose a file to upload.", true);
    return;
  }

  const formData = new FormData();
  formData.append("use_default", source === "default" ? "true" : "false");
  formData.append("num_questions", numQuestions);
  if (source === "upload") {
    formData.append("file", fileInput.files[0]);
  }

  submitBtn.disabled = true;
  setStatus("Reading document, summarizing, and generating quiz questions... this can take a bit.");

  try {
    const response = await fetch("/api/process", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Something went wrong.");
    }

    setStatus(`Done — using LLM provider "${data.provider}" on "${data.document}".`);
    renderSummary(data.summary);
    renderQuiz(data.questions);
  } catch (err) {
    setStatus(err.message || "Failed to process document.", true);
  } finally {
    submitBtn.disabled = false;
  }
});
