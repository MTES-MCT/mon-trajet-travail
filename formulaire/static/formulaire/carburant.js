// Montre la question du carburant seulement si un jour est en voiture (seul ou en covoiturage), en scooter ou à moto.
// Sans JavaScript, elle reste affichée, avec son texte d'aide ; le serveur revérifie tout.
(function () {
  const question = document.getElementById("question-carburant");
  const modes = JSON.parse(document.getElementById("modes-avec-carburant").textContent);
  const jours = document.querySelectorAll("[data-jour] select");

  function actualiser() {
    question.hidden = !Array.from(jours).some((jour) => modes.includes(jour.value));
  }

  jours.forEach((jour) => jour.addEventListener("change", actualiser));
  window.addEventListener("pageshow", actualiser); // retour arrière du navigateur
  actualiser();
})();
