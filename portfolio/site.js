const video = document.querySelector("#backdrop");
const button = document.querySelector("#motion");
const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
let motionEnabled = !preference.matches;

function updateMotion() {
  button.textContent = motionEnabled ? "Wstrzymaj tło" : "Odtwórz tło";
  if (!motionEnabled || document.hidden) {
    video.pause();
    return;
  }
  if (!video.hasAttribute("src")) video.src = video.dataset.src;
  video.play().catch(error => {
    if (error.name === "AbortError") return;
    motionEnabled = false;
    button.textContent = "Odtwórz tło";
  });
}

button.hidden = false;
button.addEventListener("click", () => {
  motionEnabled = !motionEnabled;
  updateMotion();
});
preference.addEventListener("change", event => {
  motionEnabled = !event.matches;
  updateMotion();
});
document.addEventListener("visibilitychange", updateMotion);
updateMotion();
