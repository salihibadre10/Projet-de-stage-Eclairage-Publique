import React, { useState } from 'react';

function Facture() {
  const [file, setFile] = useState(null);

  const handleChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const data = new FormData();
    data.append('fichier_excel', file);

    fetch('http://localhost:5000/facture', {
      method: 'POST',
      body: data,
    })
      .then(res => res.text())
      .then(msg => alert(msg))
      .catch(err => alert("Erreur : " + err));
  };

  return (
    <div style={{ maxWidth: 600, margin: 'auto', padding: 20 }}>
      <h2>Importer une facture de consommation</h2>
      <form onSubmit={handleSubmit}>
        <input type="file" accept=".xlsx" onChange={handleChange} required /><br /><br />
        <button type="submit">Importer</button>
      </form>
    </div>
  );
}
export default Facture;
