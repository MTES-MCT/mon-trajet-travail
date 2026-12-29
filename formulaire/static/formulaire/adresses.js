// Propose des adresses pendant la saisie (liste déroulante au modèle « combobox » de l'ARIA).
// Sans JavaScript, le champ reste utilisable : le serveur vérifie l'adresse et cite la plus proche.
(function () {
  const url = document.querySelector("[data-suggestions]").dataset.suggestions;
  const jeton = document.querySelector("[name=csrfmiddlewaretoken]").value;
  const ATTENTE = 300; // millisecondes sans frappe avant de chercher
  const LONGUEUR_MIN = 3;

  document.querySelectorAll("[data-adresse]").forEach((champ) => {
    champ.parentElement.classList.add("adresse"); // le champ ne bouge pas : il perdrait le curseur
    const liste = document.createElement("ul");
    liste.id = champ.id + "-liste";
    liste.className = "adresse__liste";
    liste.setAttribute("role", "listbox");
    liste.setAttribute("aria-label", "Adresses proposées");
    liste.hidden = true;
    const message = document.createElement("p");
    message.className = "fr-text--sm fr-mt-1v fr-mb-0";
    message.setAttribute("role", "status");
    champ.after(liste, message);

    champ.setAttribute("role", "combobox");
    champ.setAttribute("aria-autocomplete", "list");
    champ.setAttribute("aria-controls", liste.id);
    champ.setAttribute("aria-expanded", "false");

    let minuterie;
    let recherche; // la demande en cours, annulée par la suivante
    let active = -1;

    function fermer() {
      liste.hidden = true;
      active = -1;
      champ.setAttribute("aria-expanded", "false");
      champ.removeAttribute("aria-activedescendant");
    }

    function annuler() {
      clearTimeout(minuterie);
      if (recherche) recherche.abort();
    }

    function choisir(option) {
      annuler();
      champ.value = option.textContent;
      message.textContent = "";
      fermer();
    }

    function activer(rang) {
      const options = liste.children;
      active = (rang + options.length) % options.length;
      Array.from(options).forEach((option, i) => {
        option.setAttribute("aria-selected", String(i === active));
      });
      champ.setAttribute("aria-activedescendant", options[active].id);
    }

    function afficher(adresses) {
      liste.replaceChildren(
        ...adresses.map((adresse, i) => {
          const option = document.createElement("li");
          option.id = liste.id + "-" + i;
          option.setAttribute("role", "option");
          option.setAttribute("aria-selected", "false");
          option.textContent = adresse;
          option.addEventListener("click", () => choisir(option));
          return option;
        })
      );
      fermer();
      if (!adresses.length) {
        message.textContent = "Aucune adresse trouvée. Vérifiez le numéro, la rue et la ville.";
        return;
      }
      liste.hidden = false;
      champ.setAttribute("aria-expanded", "true");
      message.textContent =
        adresses.length === 1 ? "1 adresse proposée." : adresses.length + " adresses proposées.";
    }

    async function chercher() {
      recherche = new AbortController();
      const demande = recherche;
      try {
        const reponse = await fetch(url, {
          method: "POST",
          headers: { "X-CSRFToken": jeton },
          body: new URLSearchParams({ texte: champ.value }),
          signal: demande.signal,
        });
        if (!reponse.ok) throw new Error();
        const { adresses } = await reponse.json();
        if (!demande.signal.aborted) afficher(adresses);
      } catch {
        if (demande.signal.aborted) return;
        fermer();
        message.textContent =
          "Le service d'adresses ne répond pas. Votre saisie est conservée : réessayez dans quelques minutes.";
      }
    }

    champ.addEventListener("input", () => {
      annuler();
      fermer();
      message.textContent = "";
      if (champ.value.trim().length >= LONGUEUR_MIN) minuterie = setTimeout(chercher, ATTENTE);
    });

    champ.addEventListener("keydown", (evenement) => {
      if (evenement.key === "Escape") {
        annuler();
        if (liste.hidden) return;
        message.textContent = "";
        fermer();
      } else if (liste.hidden) {
        // Flèche bas : rouvre la liste.
        if (evenement.key !== "ArrowDown" || champ.value.trim().length < LONGUEUR_MIN) return;
        annuler();
        chercher();
      } else if (evenement.key === "ArrowDown") activer(active + 1);
      else if (evenement.key === "ArrowUp") activer(active < 0 ? -1 : active - 1);
      else if (evenement.key === "Enter") {
        // Sans choix, Entrée montre la première adresse au lieu d'envoyer le formulaire.
        if (active < 0) activer(0);
        else choisir(liste.children[active]);
      }
      else return;
      evenement.preventDefault();
    });

    // Un clic dans la liste ne doit pas faire quitter le champ avant le choix.
    liste.addEventListener("mousedown", (evenement) => evenement.preventDefault());
    champ.addEventListener("blur", () => {
      annuler();
      if (!liste.hidden) message.textContent = "";
      fermer();
    });

    // Le serveur ramène ici après une erreur : la liste demandée par le message est rouverte.
    if (champ.autofocus && champ.value.trim().length >= LONGUEUR_MIN) chercher();
  });
})();
