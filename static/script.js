const imageInput = document.getElementById("labelImage");
const fileName = document.getElementById("fileName");

if (imageInput) {
  imageInput.addEventListener("change", () => {
    const file = imageInput.files[0];
    fileName.textContent = file ? file.name : "No file selected";
    if (file && file.size > 5 * 1024 * 1024) {
      alert("Please choose an image smaller than 5 MB.");
      imageInput.value = "";
      fileName.textContent = "No file selected";
    }
  });
}

const form = document.getElementById("assessmentForm");
if (form) {
  form.addEventListener("submit", () => {
    const button = form.querySelector("button[type='submit']");
    button.textContent = "Checking information...";
    button.disabled = true;
  });
}

