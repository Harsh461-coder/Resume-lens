// Small helper for the compare page: shows which files were picked, and
// gives an early warning if someone selects more than the allowed limit
// (the server also checks this — this is just a faster, friendlier heads-up).

const MAX_COMPARE_FILES = 5;

const fileInput = document.getElementById("compareFiles");
const fileNote = document.getElementById("compareFileNote");

if (fileInput) {
  fileInput.addEventListener("change", () => {
    const files = Array.from(fileInput.files);

    if (files.length === 0) {
      fileNote.textContent = "PDF only · up to 5 files · 4 MB each";
      return;
    }

    if (files.length > MAX_COMPARE_FILES) {
      fileNote.textContent = `Please choose ${MAX_COMPARE_FILES} or fewer files (you selected ${files.length}).`;
      fileNote.style.color = "#e5685f";
      return;
    }

    fileNote.style.color = "";
    const names = files.map((f) => f.name).join(", ");
    fileNote.textContent = `${files.length} file(s) selected: ${names}`;
  });
}
