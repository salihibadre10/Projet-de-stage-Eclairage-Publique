import React, { useEffect, useState } from 'react';

function Visualisation() {
  const [data, setData] = useState([]);
  const [error, setError] = useState(null);
  const [contrat, setContrat] = useState("");   // filtre contrat
  const [mois, setMois] = useState("");         // filtre mois (toutes années)
  const [periode, setPeriode] = useState("");   // filtre année + mois

  const fetchData = () => {
    let url = "http://localhost:5000/visualisation";
    const params = [];

    if (contrat) params.push(`contrat=${contrat}`);
    if (mois) params.push(`mois=${mois}`);
    if (periode) params.push(`periode=${periode}`);

    if (params.length > 0) {
      url += "?" + params.join("&");
    }

    fetch(url)
      .then(res => res.json())
      .then(data => {
        if (data.error) {
          setError(data.error);
        } else {
          setData(data);
        }
      })
      .catch(err => {
        console.error("Erreur fetch:", err);
        setError("Impossible de récupérer les données. Détail : " + err.message);
      });
  };

  useEffect(() => {
    fetchData();
  }, [contrat, mois, periode]);

  if (error) return <p>{error}</p>;

  return (
    <div>
      <h2>Consommation par contrat et date</h2>

      {/* Filtres */}
      <div style={{ marginBottom: "15px" }}>
        <label>
          Contrat :
          <input
            type="text"
            value={contrat}
            onChange={(e) => setContrat(e.target.value)}
            placeholder="Numéro contrat"
          />
        </label>

        <label style={{ marginLeft: "20px" }}>
          Mois :
          <select value={mois} onChange={(e) => setMois(e.target.value)}>
            <option value="">--Tous--</option>
            <option value="01">Janvier</option>
            <option value="02">Février</option>
            <option value="03">Mars</option>
            <option value="04">Avril</option>
            <option value="05">Mai</option>
            <option value="06">Juin</option>
            <option value="07">Juillet</option>
            <option value="08">Août</option>
            <option value="09">Septembre</option>
            <option value="10">Octobre</option>
            <option value="11">Novembre</option>
            <option value="12">Décembre</option>
          </select>
        </label>

        <label style={{ marginLeft: "20px" }}>
          Période (AAAA-MM) :
          <input
            type="month"
            value={periode}
            onChange={(e) => setPeriode(e.target.value)}
          />
        </label>
      </div>

      {data.length === 0 ? (
        <p>Aucune consommation trouvée.</p>
      ) : (
        <table border="1" cellPadding="5">
          <thead>
            <tr>
              <th>Contrat</th>
              <th>Année</th>
              <th>Mois</th>
              <th>Consommation</th>
              <th>État du contrat</th>
            </tr>
          </thead>
          <tbody>
            {data.map((row, i) => (
              <tr key={i}>
                <td>{row.contrat}</td>
                <td>{row.annee}</td>
                <td>{row.mois}</td>
                <td>{row.consommation}</td>
                <td>{row.etat_contrat}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

export default Visualisation;
