import React, { useState } from "react";

export default function Analyse() {
  const [modeAnalyse, setModeAnalyse] = useState("globale");
  const [contrat, setContrat] = useState("");
  const [typePeriode, setTypePeriode] = useState("mensuelle");
  const [seuil, setSeuil] = useState("");
  const [nbAnnees, setNbAnnees] = useState(1);
  const [periode, setPeriode] = useState(""); // ex: "2021-02"

  const handleSubmit = async (e) => {
    e.preventDefault();

    const payload = {
      mode_analyse: modeAnalyse,
      contrat: modeAnalyse === "par_contrat" ? contrat : null,
      type_periode: typePeriode,
      seuil: parseFloat(seuil),
      nb_annees: parseInt(nbAnnees),
      periode: periode // on enverra "YYYY-MM"
    };

    try {
      const response = await fetch("http://localhost:5000/analyse", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!response.ok) throw new Error("Erreur lors de l'analyse");

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "analyse_resultat.xlsx";
      document.body.appendChild(a);
      a.click();
      a.remove();
    } catch (error) {
      console.error(error);
      alert("Une erreur est survenue lors de l'analyse.");
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <h2>Analyse des Consommations</h2>
      <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", maxWidth: "400px" }}>
        
        <label>
          Mode d'analyse :
          <select value={modeAnalyse} onChange={(e) => setModeAnalyse(e.target.value)}>
            <option value="globale">Globale</option>
            <option value="par_contrat">Par Contrat</option>
          </select>
        </label>

        {modeAnalyse === "par_contrat" && (
          <label>
            N° Contrat :
            <input
              type="text"
              value={contrat}
              onChange={(e) => setContrat(e.target.value)}
              required
            />
          </label>
        )}

        <label>
          Type de période :
          <select value={typePeriode} onChange={(e) => setTypePeriode(e.target.value)}>
            <option value="mensuelle">Mensuelle</option>
            <option value="annuelle">Annuelle</option>
          </select>
        </label>

        {/* Champ Mois + Année si Mensuelle */}
        {typePeriode === "mensuelle" && (
          <label>
            Mois / Année :
            <input
              type="month"
              value={periode}
              onChange={(e) => setPeriode(e.target.value)}
              required
            />
          </label>
        )}

        {/* Champ Année si Annuelle */}
        {typePeriode === "annuelle" && (
          <label>
            Année :
            <input
              type="number"
              min="1900"
              max="2100"
              value={periode}
              onChange={(e) => setPeriode(e.target.value)}
              required
            />
          </label>
        )}

        <label>
          Seuil (%) :
          <input
            type="number"
            value={seuil}
            onChange={(e) => setSeuil(e.target.value)}
            required
          />
        </label>

        <label>
          Nombre d'années précédentes :
          <input
            type="number"
            min="1"
            value={nbAnnees}
            onChange={(e) => setNbAnnees(e.target.value)}
            required
          />
        </label>

        <button type="submit" style={{ marginTop: "15px" }}>
          Analyser
        </button>
      </form>
    </div>
  );
}