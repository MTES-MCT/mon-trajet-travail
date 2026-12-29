// Montre les places et le détour seulement si l'agent peut conduire.
// Sans JavaScript, ils restent affichés ; le serveur les ignore pour un passager.
(function () {
  const questions = document.getElementById("questions-conduite");
  const roles = JSON.parse(document.getElementById("roles-qui-conduisent").textContent);
  const choix = document.querySelectorAll("input[name=role_covoiturage]");

  function actualiser() {
    questions.hidden = !Array.from(choix).some((role) => role.checked && roles.includes(role.value));
  }

  choix.forEach((role) => role.addEventListener("change", actualiser));
  window.addEventListener("pageshow", actualiser); // retour arrière du navigateur
  actualiser();
})();
