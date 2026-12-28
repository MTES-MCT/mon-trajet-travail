// Montre les jours d'une contrainte seulement si sa case est cochée.
// Sans JavaScript, ils restent affichés ; le serveur les ignore si la case est décochée.
document.querySelectorAll("[data-si-coche]").forEach((jours) => {
  const contrainte = document.getElementById(jours.dataset.siCoche);

  function actualiser() {
    jours.hidden = !contrainte.checked;
  }

  contrainte.addEventListener("change", actualiser);
  window.addEventListener("pageshow", actualiser); // retour arrière du navigateur
  actualiser();
});
