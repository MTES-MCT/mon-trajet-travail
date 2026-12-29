// Montre les gains du nombre de jours choisi. Tous sont déjà dans la page : aucun calcul ici.
// Sans JavaScript, les gains de chaque nombre de jours restent affichés, l'un sous l'autre.
(function () {
  const curseur = document.getElementById("jours");
  if (!curseur) return;
  document.getElementById("choix-jours").hidden = false; // inutile sans JavaScript
  const annonce = document.getElementById("annonce-gains");
  const cartes = Array.from(document.querySelectorAll("[data-alternative]"));

  function enJours() {
    return curseur.value + (curseur.value === "1" ? " jour" : " jours") + " par semaine";
  }

  function actualiser() {
    document.querySelectorAll("[data-jours]").forEach((bloc) => {
      bloc.hidden = bloc.dataset.jours !== curseur.value;
    });
    curseur.setAttribute("aria-valuetext", enJours());
  }

  function annoncer() {
    const gains = cartes.map((carte) => {
      const gain = carte.querySelector("[data-jours]:not([hidden]) [data-gain]");
      return carte.querySelector("h2").textContent + " : " + gain.textContent;
    });
    annonce.textContent = enJours() + ". " + gains.join(". ") + ".";
  }

  curseur.addEventListener("input", actualiser);
  curseur.addEventListener("change", annoncer); // une fois le curseur relâché
  window.addEventListener("pageshow", actualiser); // retour arrière du navigateur
  actualiser();
})();
